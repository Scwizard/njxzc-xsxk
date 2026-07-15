# dev: scwizard[njxzc]
# thanks for main login frame: sjdhome[njxzc]
import requests
import utils
import sys
import json
from loguru import logger
import time
import re
import os

# 网络等待时间
TIMEOUT = 60
# 选课等待时间
SLEEP = 0.5

if __name__ == "__main__":
    with open("data.json", "rb") as f:
        CONFIG = json.load(f)
    username = CONFIG['username']
    password = CONFIG['password']
    uuid, captcha = utils.get_captcha()
    encrypted_password = utils.encrypt_password(password)
    response = requests.post(
        "http://xsxk.njxzc.edu.cn/xsxk/auth/login",
        params={
            "loginname": username,
            "password": encrypted_password,
            "captcha": captcha.lower(),
            "uuid": uuid,
        },
        timeout=TIMEOUT,
    )
    result = response.json()
    if response.status_code != 200 or result["code"] != 200:
        logger.error("登录失败")
        logger.error(result)
        time.sleep(1)
        os.system("python main.py")
        sys.exit(2)
    logger.success("登录成功")
    token = result["data"]["token"]
    logger.success(f"取得令牌：{token}")
    # print(result)
    # token = result["data"]["token"]
    logger.info(f"学号: {result['data']['student']['XH']}")
    logger.info(f"姓名: {result['data']['student']['XM']}")
    batch_list = result["data"]["student"]["electiveBatchList"]
    if len(batch_list) != 1:
        logger.info("请选择选课批次：")
        for index, name in batch_list:
            logger.info(f"{index}: {name}")
        batch = batch_list[int(input(": "))]
    else:
        batch = batch_list[0]
    logger.info(f"选课批次: {batch['name']}")
    batchCode = batch['code']
    logger.success(f"批次代码：{batchCode}")
    response = requests.post(
        "http://xsxk.njxzc.edu.cn/xsxk/elective/user",
        headers={"Authorization": token},
        params={"batchId": batch["code"]},
        timeout=TIMEOUT,
    )
    time.sleep(1)
    logger.info("开始抢课流程")
    

    logger.info("读取体育课程选项")
    if CONFIG['TYXM'] == "":
        logger.info("未配置体育课程")
        # pass
    else:
        kc = CONFIG['TYXM'].split()
        pattern = r'\[|\]'
        kc_xh = re.sub(pattern, '', kc[1])
        kc_xh = int(kc_xh)
        # 获取所有体育课程
        ls = utils.get_TYXM(token, batchCode)
        ls = json.loads(ls.text)
        secret_val = ""
        kc_id = ""
        for _ in ls['data']['rows'][0]['tcList']:
            # print(_)
            if int(_['KXH']) == kc_xh:
                secret_val = _['secretVal']
                kc_id = _['JXBID']
                logger.info(f"锁定课程：{_['KCM']} - {_['SKJS']}")
                break
        while True:
            res = utils.add_TY_class(token, batchCode, kc_id, secret_val)
            res = json.loads(res.text)
            if res['msg'] == "本轮次选课暂未开始":
                logger.warning(res['msg'])
                time.sleep(SLEEP)
            elif res['msg'] == "管理员变更数据或账号在其他地方登录，请重新登录":
                logger.error(res['msg'])
                os.system("python main.py")
            else:
                logger.success(res['msg'])
                break

    logger.info("开始推荐课程")
    logger.info("读取推荐课程选项")
    if CONFIG['TJKC'] == "":
        logger.info("未配置推荐课程")
    else:
        kc = CONFIG['TJKC'].split()
        pattern = r'\[|\]'
        kch = int(kc[0])
        kc_xh = re.sub(pattern, '', kc[1])
        kc_xh = int(kc_xh)
        # 获取所有推荐课程
        ls = utils.get_TJKC(token, batchCode)
        ls = json.loads(ls.text)
        secret_val = ""
        kc_id = ""
        flag = False
        for _ in ls['data']['rows']:
            for __ in _['tcList']:
            # print(_)
                if int(__['KXH']) == kc_xh and int(__['KCH']) == kch:
                    secret_val = __['secretVal']
                    kc_id = __['JXBID']
                    logger.info(f"锁定课程：{__['KCM']} - {__['SKJS']}")
                    flag = True
                    break
            if flag:
                break
        while True:
            res = utils.add_TY_class(token, batchCode, kc_id, secret_val)
            res = json.loads(res.text)
            if res['msg'] == "本轮次选课暂未开始":
                logger.warning(res['msg'])
                time.sleep(SLEEP)
            elif res['msg'] == "管理员变更数据或账号在其他地方登录，请重新登录":
                logger.error(res['msg'])
                os.system("python main.py")
            else:
                logger.success(res['msg'])
                break
    
    logger.info("开始抢通识选修课")
    if CONFIG['TSXX'] == []:
        logger.info("未配置通识选修课程")
    else:
        ls = utils.get_XGKC(token, batchCode)
        ls = json.loads(ls.text)
        for _ in CONFIG['TSXX']:
            logger.info("读取你的通识选修课程选项")
            kc = _.split()
            pattern = r'\[|\]'
            kch = int(kc[0])
            kc_xh = re.sub(pattern, '', kc[1])
            kc_xh = int(kc_xh)
            secret_val = ""
            kc_id = ""
            for __ in ls['data']['rows']:
                # print(_)
                if int(__['KXH']) == kc_xh and int(__['KCH']) == kch:
                    secret_val = __['secretVal']
                    kc_id = __['JXBID']
                    logger.info(f"锁定课程：{__['KCM']} - {__['SKJS']}")
                    break
            while True:
                res = utils.add_XX_class(token, batchCode, kc_id, secret_val)
                res = json.loads(res.text)
                if res['msg'] == "本轮次选课暂未开始":
                    logger.warning(res['msg'])
                    time.sleep(SLEEP)
                elif res['msg'] == "管理员变更数据或账号在其他地方登录，请重新登录":
                    logger.error(res['msg'])
                    os.system("python main.py")
                else:
                    logger.success(res['msg'])
                    break
    result = response.json()
    logger.info("脚本运行结束")
    if response.status_code != 200 or result["code"] != 200:
        print("选择选课批次失败")
        print(result)
        sys.exit(3)