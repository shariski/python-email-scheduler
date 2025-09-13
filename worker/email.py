import time

def send_email(payload: dict) -> bool:
    print(payload)

    time.sleep(1)

    if payload["id"] % 2 == 0:
        return False
    
    return True