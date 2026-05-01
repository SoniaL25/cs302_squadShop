import threading
import uvicorn
from app import main  # your FastAPI app

# from app import user_grpc_server  # file containing serve()
from app import user_service


def start_http():
    uvicorn.run(main.app, host="0.0.0.0", port=8002)


def start_grpc():
    user_service.serve()


if __name__ == "__main__":
    t1 = threading.Thread(target=start_http)
    t2 = threading.Thread(target=start_grpc)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
