from typing import TYPE_CHECKING
from sqlalchemy import Integer, String, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship
from db import Base, engine, handle_db_error

if TYPE_CHECKING:
    from .document_model import Document

class Signer(Base):
    __tablename__ = "signer"

    signer_id: Mapped[int] = mapped_column(Integer, primary_key = True)
    fullname: Mapped[str] = mapped_column(String, nullable = False)
    signer_role: Mapped[str] = mapped_column(String, nullable = False)

    documents: Mapped[list["Document"]] = relationship(secondary = "signer_document", back_populates = "signers")


def get_all_signers():
    with Session(engine) as session:
        try:
            stmt = select(Signer).order_by(Signer.signer_id)
            signers = session.scalars(stmt).all()
            return [(s.signer_id, s.fullname, s.signer_role) for s in signers]
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return []


def add_signer(signer_id, fullname, signer_role):
    with Session(engine) as session:
        try:
            signer = Signer(
                signer_id=signer_id,
                fullname=fullname,
                signer_role=signer_role,
            )
            session.add(signer)
            session.commit()
        except SQLAlchemyError as err:
            handle_db_error(err, session)


def update_signer(signer_id, fullname, signer_role):
    with Session(engine) as session:
        try:
            signer = session.get(Signer, signer_id)
            if signer is None:
                return 0
            signer.fullname = fullname
            signer.signer_role = signer_role
            session.commit()
            return 1
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return 0


def delete_signer(signer_id):
    with Session(engine) as session:
        try:
            signer = session.get(Signer, signer_id)
            if signer is None:
                return 0
            session.delete(signer)
            session.commit()
            return 1
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return 0