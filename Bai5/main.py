from sqlalchemy.orm import declarative_base, sessionmaker, Session
from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String

DB_URL = "mysql+pymysql://root:123456@localhost:3306/shipments"

engine = create_engine(DB_URL)

# này là 1 class
SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)
Base = declarative_base()


app = FastAPI()


Base.metadata.create_all(bind=engine)


class ShipmentModel(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True)
    tracking_number = Column(String(50), unique=True, nullable=False)
    status = Column(String(50))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/shipments/{shipment_id}")
def get_shipment_by_id(shipment_id: int, db: Session = Depends(get_db)):
    shipment = db.query(ShipmentModel).filter(ShipmentModel.id == shipment_id).first()

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy mã vận đơn"
        )

    return {
        "status": 200,
        "data": {
            "id": shipment.id,
            "tracking_number": shipment.tracking_number,
            "status": shipment.status,
        },
    }



# Phần 1. Phân tích Input/Output
# API nhận đầu vào là shipment_id (kiểu int) thông qua đường dẫn GET /shipments/{shipment_id} để tra cứu thông tin vận đơn. Nếu tìm thấy dữ liệu hệ thống trả về 200 OK cùng thông tin vận đơn. Nếu không tìm thấy, hệ thống trả về 404 Not Found với thông báo lỗi phù hợp

# Phần 2. So sánh và lựa chọn giải pháp
# Có hai cách để tìm vận đơn:
# Cách thứ nhất dùng .all() sẽ lấy toàn bộ dữ liệu từ database rồi mới tìm trong Python, gây tốn RAM và chậm khi dữ liệu lớn
# Cách thứ hai dùng .filter().first() sẽ để MySQL tìm trực tiếp và chỉ trả về một bản ghi, giúp tiết kiệm tài nguyên và tăng tốc độ xử lý. Vì API chỉ cần tìm một vận đơn nên .first() là giải pháp tối ưu hơn