from firebase_admin import messaging

def send_push(tokens, title, body, data=None):
    if not tokens:
        return

    for token in tokens:
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data=data or {},
            token=token
        )
        try:
            messaging.send(message)
        except Exception as e:
            print("FCM ERROR:", e)
