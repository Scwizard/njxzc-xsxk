# 有时候 有时候
# 我会相信一切有尽头
# 相聚离开 都有时候
# 没有什么会永垂不朽

import base64
import sys
import requests
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import ddddocr


# 网络等待时间。
TIMEOUT = 3

# config.json格式，任意课程字段可留空表示不抢这门课。
#
# {
#   "username": "21111111",                      <- 用户名
#   "password": "1145141919810"                  <- 密码
#   "TJKC": "114514191 [98]",                    <- 推荐课程
#   "TYXM": "191981011 [45]",                    <- 体育课程
#   "TSXX": ["114514191 [98]","191981011 [45]"]  <- 通识选修
# }


# 获取验证码，验证码会输出到当前文件夹的captcha.png里，用ddddocr自动处理。
def get_captcha() -> tuple[str, str]:
    req = requests.post("http://xsxk.njxzc.edu.cn/xsxk/auth/captcha", timeout=TIMEOUT)
    result = req.json()
    if req.status_code != 200 or result["code"] != 200:
        print("获取验证码失败")
        print(result)
        sys.exit(1)
    uuid = result["data"]["uuid"]
    captcha_img_base64: str = result["data"]["captcha"][len("data:image/png;base64,") :]
    captcha_img = base64.b64decode(captcha_img_base64)
    with open("captcha.png", "wb") as file:
        file.write(captcha_img)
        # file.close()
    with open("captcha.png", "rb") as f:
        ocr = ddddocr.DdddOcr(show_ad=False)
        image = f.read()
        captcha = ocr.classification(image)
    return uuid, captcha


# 登录时提交的密码需要AES ECB加密，密钥就在登录页面的HTML文件里。
def encrypt_password(password: str) -> bytes:
    cipher = Cipher(
        algorithms.AES("MWMqg2tPcDkxcm11".encode()),
        modes.ECB(),
        backend=default_backend(),
    )
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()  # type: ignore
    padded_password = padder.update(password.encode()) + padder.finalize()
    encrypted_password = encryptor.update(padded_password)
    final_password = base64.b64encode(encrypted_password)
    return final_password

def get_TYXM(token, batchId):
    # 获取体育课程
    cookies = {
        'Authorization': f'{token}',
    }

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Authorization': f'{token}',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json;charset=UTF-8',
        'Origin': 'http://xsxk.njxzc.edu.cn',
        'Referer': f'http://xsxk.njxzc.edu.cn/xsxk/elective/grablessons?batchId={batchId}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
        'batchId': f'{batchId}',
        # 'Cookie': 'Authorization=eyJhbGciOiJIUzUxMiJ9.eyJ0aW1lIjoxNzg0MDI1MzQ4ODc4LCJsb2dpbl91c2VyX2tleSI6IjI1MDIwODA0IiwidG9rZW4iOiJ0NTYzNmszYmNvajhucTFjNmxpc211bDg3OCJ9.PXiUgq7zTh7EJ9KwrX4_RhYgC1N0z7gQIrdFzZCcYlJwXZTj5mUD-Xh9Tpm32gWcC9VWunkrPNYHt6e2rgmPwA',
    }

    json_data = {
        'teachingClassType': 'TYKC',
        'pageNumber': 1,
        'pageSize': 100,
        'orderBy': '',
        'campus': '1',
    }

    response = requests.post(
        'http://xsxk.njxzc.edu.cn/xsxk/elective/clazz/list',
        cookies=cookies,
        headers=headers,
        json=json_data,
        verify=False,
    )
    return response

def get_XGKC(token, batchId):
    cookies = {
        'route': f'{batchId}',
        'Authorization': f'{token}',
    }

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Authorization': f'{token}',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json;charset=UTF-8',
        'Origin': 'http://xsxk.njxzc.edu.cn',
        'Referer': f'http://xsxk.njxzc.edu.cn/xsxk/elective/grablessons?batchId={batchId}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
        'batchId': f'{batchId}',
        # 'Cookie': 'route=03dc8e96320160ef4e22a7b73b46c446; Authorization=eyJhbGciOiJIUzUxMiJ9.eyJ0aW1lIjoxNzg0MDMwMDMwMjkxLCJsb2dpbl91c2VyX2tleSI6IjI1MDIwODA0IiwidG9rZW4iOiI1N25tYTBxaXRxaGdncXVzYzMzdXQzaTNnYyJ9.E20_mGHYKC2epa7AmXLc2PiCL2rnnt6GpRfFCNaJ49r-B0_hvtrAD7aX-KkjFNJPYdpGncOwoNFYvMzyzuBL3w',
    }

    json_data = {
        'teachingClassType': 'XGKC',
        'pageNumber': 1,
        'pageSize': 2000,
        'orderBy': '',
        'campus': '1',
    }

    response = requests.post(
        'http://xsxk.njxzc.edu.cn/xsxk/elective/clazz/list',
        cookies=cookies,
        headers=headers,
        json=json_data,
        verify=False,
    )
    return response

def get_TJKC(token, batchId):
    cookies = {
        'route': f'{batchId}',
        'Authorization': f'{token}',
    }

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Authorization': f'{token}',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json;charset=UTF-8',
        'Origin': 'http://xsxk.njxzc.edu.cn',
        'Referer': f'http://xsxk.njxzc.edu.cn/xsxk/elective/grablessons?batchId={batchId}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
        'batchId': f'{batchId}',
        # 'Cookie': 'route=03dc8e96320160ef4e22a7b73b46c446; Authorization=eyJhbGciOiJIUzUxMiJ9.eyJ0aW1lIjoxNzg0MDMwMDMwMjkxLCJsb2dpbl91c2VyX2tleSI6IjI1MDIwODA0IiwidG9rZW4iOiI1N25tYTBxaXRxaGdncXVzYzMzdXQzaTNnYyJ9.E20_mGHYKC2epa7AmXLc2PiCL2rnnt6GpRfFCNaJ49r-B0_hvtrAD7aX-KkjFNJPYdpGncOwoNFYvMzyzuBL3w',
    }

    json_data = {
        'teachingClassType': 'TJKC',
        'pageNumber': 1,
        'pageSize': 2000,
        'orderBy': '',
        'campus': '1',
    }

    response = requests.post(
        'http://xsxk.njxzc.edu.cn/xsxk/elective/clazz/list',
        cookies=cookies,
        headers=headers,
        json=json_data,
        verify=False,
    )
    return response

def add_TY_class(token, batchId, clazzId, secretVal):
    cookies = {
        'Authorization': f'{token}',
    }

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Authorization': f'{token}',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': 'http://xsxk.njxzc.edu.cn',
        'Referer': f'http://xsxk.njxzc.edu.cn/xsxk/elective/grablessons?batchId={batchId}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
        'batchId': f'{batchId}',
        # 'Cookie': 'Authorization=eyJhbGciOiJIUzUxMiJ9.eyJ0aW1lIjoxNzg0MDI1MzQ4ODc4LCJsb2dpbl91c2VyX2tleSI6IjI1MDIwODA0IiwidG9rZW4iOiJ0NTYzNmszYmNvajhucTFjNmxpc211bDg3OCJ9.PXiUgq7zTh7EJ9KwrX4_RhYgC1N0z7gQIrdFzZCcYlJwXZTj5mUD-Xh9Tpm32gWcC9VWunkrPNYHt6e2rgmPwA',
    }

    data = {
        'clazzType': 'TYKC',
        'clazzId': clazzId,
        'secretVal': secretVal,
        'needBook': '',
    }

    response = requests.post(
        'http://xsxk.njxzc.edu.cn/xsxk/elective/clazz/add',
        cookies=cookies,
        headers=headers,
        data=data,
        verify=False,
    )
    return response

def add_XX_class(token, batchId, clazzId, secretVal):
    cookies = {
        'route': f'{batchId}',
        'Authorization': f'{token}',
    }

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Authorization': f'{token}',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': 'http://xsxk.njxzc.edu.cn',
        'Referer': f'http://xsxk.njxzc.edu.cn/xsxk/elective/grablessons?batchId={batchId}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
        'batchId': f'{batchId}',
        # 'Cookie': 'route=03dc8e96320160ef4e22a7b73b46c446; Authorization=eyJhbGciOiJIUzUxMiJ9.eyJ0aW1lIjoxNzg0MDMwMDMwMjkxLCJsb2dpbl91c2VyX2tleSI6IjI1MDIwODA0IiwidG9rZW4iOiI1N25tYTBxaXRxaGdncXVzYzMzdXQzaTNnYyJ9.E20_mGHYKC2epa7AmXLc2PiCL2rnnt6GpRfFCNaJ49r-B0_hvtrAD7aX-KkjFNJPYdpGncOwoNFYvMzyzuBL3w',
    }

    data = {
        'clazzType': 'XGKC',
        'clazzId': clazzId,
        'secretVal': secretVal,
        'needBook': '',
    }

    response = requests.post(
        'http://xsxk.njxzc.edu.cn/xsxk/elective/clazz/add',
        cookies=cookies,
        headers=headers,
        data=data,
        verify=False,
    )
    return response

def add_class(token, batchId, clazzId, secretVal, typ):
    cookies = {
        'route': f'{batchId}',
        'Authorization': f'{token}',
    }

    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Authorization': f'{token}',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': 'http://xsxk.njxzc.edu.cn',
        'Referer': f'http://xsxk.njxzc.edu.cn/xsxk/elective/grablessons?batchId={batchId}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
        'batchId': f'{batchId}',
        # 'Cookie': 'route=03dc8e96320160ef4e22a7b73b46c446; Authorization=eyJhbGciOiJIUzUxMiJ9.eyJ0aW1lIjoxNzg0MDMwMDMwMjkxLCJsb2dpbl91c2VyX2tleSI6IjI1MDIwODA0IiwidG9rZW4iOiI1N25tYTBxaXRxaGdncXVzYzMzdXQzaTNnYyJ9.E20_mGHYKC2epa7AmXLc2PiCL2rnnt6GpRfFCNaJ49r-B0_hvtrAD7aX-KkjFNJPYdpGncOwoNFYvMzyzuBL3w',
    }

    data = {
        'clazzType': f'{typ}',
        'clazzId': clazzId,
        'secretVal': secretVal,
        'needBook': '',
    }

    response = requests.post(
        'http://xsxk.njxzc.edu.cn/xsxk/elective/clazz/add',
        cookies=cookies,
        headers=headers,
        data=data,
        verify=False,
    )
    return response