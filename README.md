# **南京晓庄学院 学生选课系统自动化脚本**

njxzc-xsxk

😶‍🌫️ **目录结构**
│  captcha.png            <-  验证码
│  data.json	         <-  账号、密码、课程选择配置
│  main.py		   <-  主程序
│  requirements.txt   <-  依赖包
│  utils.py                    <-  工具类

🤔 **食用教程**

（默认您已经安装了Python3）

1. 把电脑开机，并确保英特网连接。

2. 克隆本仓库。

3. 切换到脚本所在的目录，执行如下命令，安装脚本。 （不行就查一下自己的环境变量对不对，有python可以把pip替换成python -m pip）

   ```
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

4. 修改 data.json ，按照如下格式：

  ```json
     {
       "username": "21111111",                      <- 用户名
       "password": "1145141919810"                  <- 密码
       "TJKC": "114514191 [98]",                    <- 推荐课程
       "TYXM": "191981011 [45]",                    <- 体育课程
       "TSXX": ["114514191 [98]","191981011 [45]"]  <- 通识选修
    }
  ```

5. 执行主程序 main.py ：

    ```python
    python main.py
    或者
    python3 main.py
    ```

👌 **给我捐点**

![donation](https://raw.githubusercontent.com/Scwizard/jiangsu-safety-competition/refs/heads/main/donation.jpg)
