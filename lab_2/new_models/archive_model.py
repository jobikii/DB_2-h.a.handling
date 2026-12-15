from typing import TYPE_CHECKING
from sqlalchemy import Boolean, Integer, String, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship
from db import Base, engine, handle_db_error

if TYPE_CHECKING:
    from document_model import Document

class Archive(Base):
    __tablename__ = "archive"

    archive_id: Mapped[int] = mapped_column(Integer, primary_key = True)
    adress: Mapped[str] = mapped_column(String, nullable = False)
    public_state: Mapped[bool] = mapped_column(Boolean, nullable = False)
    ownership: Mapped[str] = mapped_column(String, nullable = False)

    documents: Mapped[list["Document"]] = relationship(back_populates = "archive")


def get_all_archives():
    with Session(engine) as session:
        try:
            stmt = select(Archive).order_by(Archive.archive_id)
            archives = session.scalars(stmt).all()
            return [(a.archive_id, a.adress, a.public_state, a.ownership)for a in archives]
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return []


def add_archive(archive_id, adress, public_state, ownership):
    with Session(engine) as session:
        try:
            archive = Archive(
                archive_id=archive_id,
                adress=adress,
                public_state=public_state,
                ownership=ownership,
            )
            session.add(archive)
            session.commit()
        except SQLAlchemyError as err:
            handle_db_error(err, session)


def update_archive(archive_id, adress, public_state, ownership):
    with Session(engine) as session:
        try:
            archive = session.get(Archive, archive_id)
            if archive is None:
                return 0
            archive.adress = adress
            archive.public_state = public_state
            archive.ownership = ownership
            session.commit()
            return 1
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return 0


def delete_archive(archive_id):
    with Session(engine) as session:
        try:
            archive = session.get(Archive, archive_id)
            if archive is None:
                return 0
            session.delete(archive)
            session.commit()
            return 1
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return 0