import asyncio
from pathlib import Path

from bilibili_api.login_v2 import (
    QrCodeLogin,
    QrCodeLoginChannel,
    QrCodeLoginEvents,
)

from bilibili_mcp.auth import CredentialStatus, validate_save_and_reload

CRED_FILE = Path(__file__).parent / "bili_credential.json"
QRCODE_FILE = Path(__file__).parent / "bili_login_qrcode.png"


async def main():
    qr = QrCodeLogin(platform=QrCodeLoginChannel.TV)
    await qr.generate_qrcode()
    QRCODE_FILE.write_bytes(qr.get_qrcode_picture().content)
    print(f"二维码图片已保存到 {QRCODE_FILE}")
    print("\n请打开该图片，用B站App扫描二维码（180秒内有效）\n")

    while True:
        state = await qr.check_state()
        if state == QrCodeLoginEvents.SCAN:
            print("等待扫码...")
        elif state == QrCodeLoginEvents.CONF:
            print("已扫码，请在手机上确认...")
        elif state == QrCodeLoginEvents.TIMEOUT:
            print("❌ 二维码超时，请重新运行")
            return
        elif state == QrCodeLoginEvents.DONE:
            break
        await asyncio.sleep(2)

    try:
        credential = qr.get_credential()
    except Exception as error:
        print(f"凭证提取失败（{type(error).__name__}），未保存凭证")
        return

    result = await validate_save_and_reload(CRED_FILE, credential)
    if result.status != CredentialStatus.VALID:
        print(f"登录态验证失败（{result.status.value}），未保存有效凭证")
        return
    print(f"\n登录成功！凭证已验证并保存到 {CRED_FILE}")


def run() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    run()
