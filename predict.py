import time  # 导入time模块，用于时间相关的函数
import cv2  # 导入OpenCV库，用于图像和视频处理
import rospy
import numpy as np  # 导入NumPy库，用于数组和数值计算
from openni import openni2  # 导入OpenNI库，用于深度摄像头操作
from geometry_msgs.msg import Twist
from std_msgs.msg import String  # 从标准消息中导入字符串消息类型
from PIL import Image  # 导入PIL库，用于图像处理
from yolo import YOLO  # 导入YOLO检测模型

rospy.init_node("robot_control")
pub_cmd_vel = rospy.Publisher("cmd_vel", Twist, queue_size=1)
pub_results = rospy.Publisher("speak", String, queue_size=1)

cmd_vel = Twist()
rate = rospy.Rate(0.5)


def run_right():
    cmd_vel.linear.x = 0  # 前进速度为0.3 m/s
    cmd_vel.angular.z = 1
    pub_cmd_vel.publish(cmd_vel)  # 发布移动命令
    time.sleep(2)  # 前进2秒
    rate = rospy.Rate(10)
    get_frame(color_stream, img_path, yolo, pub_results, crop, count)

def run():
    cmd_vel.linear.x = 0.3  # 前进速度为0.3 m/s
    cmd_vel.angular.z = 0
    pub_cmd_vel.publish(cmd_vel)  # 发布移动命令
    time.sleep(2)  # 前进2秒
    rate = rospy.Rate(10)
    get_frame(color_stream, img_path, yolo, pub_results, crop, count)

def walk():
    length_time = 5
    width_time = 3
    times = 0
    while not rospy.is_shutdown():
        if length_time <= times <= (length_time+1):
            run_right()
            times += 1
        elif (length_time+width_time) <= times <= (length_time+width_time+1):
            run_right()
            times += 1
        elif ((length_time*2)+width_time) <= times <= ((length_time*2)+width_time+1):
            run_right()
            times += 1
        elif ((2*length_time)+(2*width_time))<= times <= ((2*length_time)+(2*width_time)+1):
            run_right()
            times += 1
        else:
            run()
            times += 1


def talker(pub, hello_str, times, pub_cmd_vel, cmd_vel):  # 传递 pub_cmd_vel 和 cmd_vel
    rate = rospy.Rate(0.5)  # 设置循环频率
    i = 0  # 初始化计数器
    ite = 2 if times == 1 else 1  # 根据次数决定迭代次数
    while i < ite:  # 循环发布消息
        rospy.loginfo(hello_str)  # 打印日志
        pub.publish(hello_str)  # 发布消息
        rate.sleep()  # 按照设置的频率等待
        i += 1

def jiance(image, yolo, crop):
    r_image,classes_nums = yolo.detect_image(image, crop=crop, count=True)  # 使用YOLO检测图像
    r_image.show()  # 显示检测后的图像
    notfallen_num = int(classes_nums[1])
    falle_nums = int(classes_nums[0])
    if notfallen_num > 0:
        result_str = '未检测到跌倒'
        print(result_str)
        talk(result_str)
    elif falle_nums > 0:
        result_str = '检测到跌倒'
        print(result_str)
        talk(result_str)


def talk(results):  # 传递 pub_cmd_vel 和 cmd_vel
    for i in range(1):
        pub_results.publish(results)
        rate.sleep()


def camer_open():  # 定义打开摄像头的函数
    openni2.initialize()  # 初始化OpenNI
    dev = openni2.Device.open_any()  # 打开任意设备（通常是深度摄像头）
    print(dev.get_device_info())  # 输出设备信息
    color_stream = dev.create_color_stream()  # 创建彩色流
    color_stream.start()  # 启动彩色流
    return color_stream  # 返回彩色流


def camera_close(color_stream):  # 定义关闭摄像头的函数
    color_stream.stop()
    openni2.unload()

def get_frame(color_stream, img_path, yolo, pub_results, crop, count):  # 定义获取图像帧的函数
    cframe = color_stream.read_frame()  # 从摄像头读取一帧图像
    cframe_data = np.array(cframe.get_buffer_as_triplet()).reshape([480, 640, 3])  # 获取帧数据，并重塑为480x640x3数组
    r_img = cframe_data[:, :, 0]  # 获取红通道
    g_img = cframe_data[:, :, 1]  # 获取绿通道
    b_img = cframe_data[:, :, 2]  # 获取蓝通道
    # 将数据格式调整为BGR格式并写入文件
    cframe_data = np.transpose(np.array([b_img, g_img, r_img]), [1, 2, 0])
    cv2.imwrite(img_path, cframe_data)  # 保存图像为指定路径
    try:
        image = Image.open(img_path)  # 尝试打开刚保存的图像
    except:
        print('Open Error! Try again!')  # 如果打开失败，则显示错误信息并继续循环
    else:
        jiance(image, yolo, crop)
    time.sleep(3)  # 暂停5秒

    if cv2.waitKey(1) & 0xFF == ord('q'):  # 检测键盘输入，如果按下'q'，则退出
        camera_close(color_stream)  # 关闭摄像头



if __name__ == "__main__":  # 确保只有在直接运行此脚本时才执行以下代码
    yolo = YOLO()  # 创建YOLO对象，初始化目标检测模型
    # ----------------------------------------------------------------------------------------------------------#
    #   mode用于指定测试的模式：
    #   'predict'           表示单张图片预测，如果想对预测过程进行修改，如保存图片，截取对象等，可以先看下方详细的注释
    #   'video'             表示视频检测，可调用摄像头或者视频进行检测，详情查看下方注释。
    #   'fps'               表示测试fps，使用的图片是img里面的street.jpg，详情查看下方注释。
    #   'dir_predict'       表示遍历文件夹进行检测并保存。默认遍历img文件夹，保存img_out文件夹，详情查看下方注释。
    #   'heatmap'           表示进行预测结果的热力图可视化，详情查看下方注释。
    #   'export_onnx'       表示将模型导出为onnx，需要pytorch1.7.1以上。
    # ----------------------------------------------------------------------------------------------------------#
    mode = "predict"  # 设置操作模式为预测
    # -------------------------------------------------------------------------#
    #   crop                指定了是否在单张图片预测后对目标进行截取
    #   count               指定了是否进行目标的计数
    #   crop、count仅在mode='predict'时有效
    # -------------------------------------------------------------------------#
    crop = False  # 是否裁剪图像
    count = True  # 是否计数物体
    # ----------------------------------------------------------------------------------------------------------#
    #   video_path          用于指定视频的路径，当video_path=0时表示检测摄像头
    #                       想要检测视频，则设置如video_path = "xxx.mp4"即可，代表读取出根目录下的xxx.mp4文件。
    #   video_save_path     表示视频保存的路径，当video_save_path=""时表示不保存
    #                       想要保存视频，则设置如video_save_path = "yyy.mp4"即可，代表保存为根目录下的yyy.mp4文件。
    #   video_fps           用于保存的视频的fps
    #
    #   video_path、video_save_path和video_fps仅在mode='video'时有效
    #   保存视频时需要ctrl+c退出或者运行到最后一帧才会完成完整的保存步骤。
    # ----------------------------------------------------------------------------------------------------------#
    video_path = 0  # 视频输入路径，设为0表示使用默认摄像头
    video_save_path = ""  # 视频保存路径（未使用）
    video_fps = 25.0  # 保存视频的帧率
    # ----------------------------------------------------------------------------------------------------------#
    #   test_interval       用于指定测量fps的时候，图片检测的次数。理论上test_interval越大，fps越准确。
    #   fps_image_path      用于指定测试的fps图片
    #
    #   test_interval和fps_image_path仅在mode='fps'有效
    # ----------------------------------------------------------------------------------------------------------#
    test_interval = 100  # 测试时的时间间隔
    fps_image_path = "img/street.jpg"  # 测试FPS的图片路径
    # -------------------------------------------------------------------------#
    #   dir_origin_path     指定了用于检测的图片的文件夹路径
    #   dir_save_path       指定了检测完图片的保存路径
    #
    #   dir_origin_path和dir_save_path仅在mode='dir_predict'时有效
    # -------------------------------------------------------------------------#
    dir_origin_path = "img/"  # 原始图像目录
    dir_save_path = "img_out/"  # 处理后图像保存目录
    # -------------------------------------------------------------------------#
    #   heatmap_save_path仅在mode='heatmap'有效
    # -------------------------------------------------------------------------#
    heatmap_save_path = "model_data/heatmap_vision.png"  # 热力图保存路径
    # -------------------------------------------------------------------------#
    #   simplify            使用Simplify onnx
    #   onnx_save_path      指定了onnx的保存路径
    # -------------------------------------------------------------------------#
    simplify = True  # 是否简化模型
    onnx_save_path = "model_data/models.onnx"  # ONNX模型保存路径
    # -------------------------------------------------------------------------#
    #    ROS节点初始化
    # -------------------------------------------------------------------------#

    img_path = "./1.jpg"

    if mode == "predict":  # 如果模式为预测
        '''
        1、如果想要进行检测完的图片的保存，利用r_image.save("img.jpg")即可保存，直接在predict.py里进行修改即可。
        2、如果想要获得预测框的坐标，可以进入yolo.detect_image函数，在绘图部分读取top，left，bottom，right这四个值。
        3、如果想要利用预测框截取下目标，可以进入yolo.detect_image函数，在绘图部分利用获取到的top，left，bottom，right这四个值
        在原图上利用矩阵的方式进行截取。
        4、如果想要在预测图上写额外的字，比如检测到的特定目标的数量，可以进入 yolo.detect_image函数，在绘图部分对predicted_class进行判断，
        比如判断if predicted_class == 'car': 即可判断当前目标是否为车，然后记录数量即可。利用draw.text即可写字。
        '''
        color_stream = camer_open()  # 打开摄像头
        walk()
    else:  # 如果模式不匹配
        raise AssertionError(
            "Please specify the correct mode: 'predict', 'video', 'fps', 'heatmap', 'export_onnx', 'dir_predict'.")  # 抛出异常提示用户输入正确的模式
