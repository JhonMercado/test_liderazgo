from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database import Base


class Resultado(Base):
    __tablename__ = "resultados"

    id = Column(Integer, primary_key=True, index=True)

    nombre = Column(String(100), nullable=False)

    conteoacciondinamica = Column(Integer)
    conteopoderpersonal = Column(Integer)
    conteointeraccionpersonal = Column(Integer)
    conteotrabajoequipoplanificacion = Column(Integer)

    total = Column(Integer)

    fecha = Column(DateTime, default=datetime.now)