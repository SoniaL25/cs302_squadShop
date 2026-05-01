import grpc
from concurrent import futures
from sqlalchemy.orm import Session
from generated import user_pb2, user_pb2_grpc
from app.db import SessionLocal
from app.models import User, UserAddress
from app.db import Base, engine, SessionLocal
from app.models import User

Base.metadata.create_all(bind=engine)


class UserService(user_pb2_grpc.UserServiceServicer):
    def GetUserById(self, request, context):
        db: Session = SessionLocal()
        user = db.query(User).filter(User.id == request.id).first()
        db.close()

        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            return user_pb2.UserResponse()

        return user_pb2.UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            picture=user.picture,
            google_id=user.google_id,
        )

    def GetUserByGoogleId(self, request, context):
        db: Session = SessionLocal()
        try:
            # Try lookup by google_id first
            user = db.query(User).filter(User.google_id == request.google_id).first()

            # ✅ Fallback: also check by email if not found
            if not user:
                user = db.query(User).filter(User.email == request.google_id).first()

            if not user:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details("User not found with given Google ID or email")
                return user_pb2.UserResponse()

            return user_pb2.UserResponse(
                id=user.id,
                email=user.email,
                name=user.name,
                picture=user.picture,
                google_id=user.google_id,
            )

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Internal error: {str(e)}")
            return user_pb2.UserResponse()
        finally:
            db.close()

    def CreateUser(self, request, context):
        db: Session = SessionLocal()

        existing_user = db.query(User).filter(User.email == request.email).first()
        # if existing_user:
        #     context.set_code(grpc.StatusCode.ALREADY_EXISTS)
        #     context.set_details("User already exists with this email")
        #     db.close()
        #     return user_pb2.UserResponse()
        if existing_user:
            if context:
                context.set_code(grpc.StatusCode.ALREADY_EXISTS)
                context.set_details("User already exists with this email")
            return user_pb2.UserResponse(
                id=existing_user.id,
                email=existing_user.email,
                name=existing_user.name,
                picture=existing_user.picture,
                google_id=existing_user.google_id,
            )

        new_user = User(
            email=request.email,
            name=request.name,
            picture=request.picture,
            google_id=request.google_id,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        db.close()

        return user_pb2.UserResponse(
            id=new_user.id,
            email=new_user.email,
            name=new_user.name,
            picture=new_user.picture,
            google_id=new_user.google_id,
        )

    def ListUsers(self, request, context):
        db: Session = SessionLocal()
        users = db.query(User).all()
        db.close()

        return user_pb2.ListUsersResponse(
            users=[
                user_pb2.UserResponse(
                    id=u.id,
                    email=u.email,
                    name=u.name,
                    picture=u.picture,
                    google_id=u.google_id,
                )
                for u in users
            ]
        )

    def GetUserByEmail(self, request, context):
        db: Session = SessionLocal()
        user = db.query(User).filter(User.email == request.email).first()
        db.close()

        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found with given email")
            return user_pb2.UserResponse()

        return user_pb2.UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            picture=user.picture,
            google_id=user.google_id,
        )

    def AddUserAddress(self, request, context):
        db: Session = SessionLocal()
        user = db.query(User).filter(User.id == request.user_id).first()

        if not user:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            db.close()
            return user_pb2.UserAddressResponse()

        existing_address = (
            db.query(UserAddress).filter(UserAddress.user_id == request.user_id).first()
        )

        if existing_address:
            # Update existing address
            existing_address.street = request.street
            existing_address.city = request.city
            existing_address.state = request.state
            existing_address.postal_code = request.postal_code
            existing_address.country = request.country
            db.commit()
            db.refresh(existing_address)
            db.close()
            return user_pb2.UserAddressResponse(
                user_id=existing_address.user_id,
                street=existing_address.street,
                city=existing_address.city,
                state=existing_address.state,
                postal_code=existing_address.postal_code,
                country=existing_address.country,
            )

        # Create a new address
        new_address = UserAddress(
            user_id=request.user_id,
            street=request.street,
            city=request.city,
            state=request.state,
            postal_code=request.postal_code,
            country=request.country,
        )
        db.add(new_address)
        db.commit()
        db.refresh(new_address)
        db.close()

        return user_pb2.UserAddressResponse(
            user_id=new_address.user_id,
            street=new_address.street,
            city=new_address.city,
            state=new_address.state,
            postal_code=new_address.postal_code,
            country=new_address.country,
        )

    def GetUserAddress(self, request, context):
        db: Session = SessionLocal()
        address = (
            db.query(UserAddress).filter(UserAddress.user_id == request.user_id).first()
        )
        db.close()

        if not address:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("Address not found for this user")
            return user_pb2.UserAddressResponse()

        return user_pb2.UserAddressResponse(
            user_id=address.user_id,
            street=address.street,
            city=address.city,
            state=address.state,
            postal_code=address.postal_code,
            country=address.country,
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(UserService(), server)
    server.add_insecure_port("[::]:50051")
    print(" gRPC UserService running on port 50051")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
