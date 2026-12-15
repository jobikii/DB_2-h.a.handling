from datetime import date
from typing import TYPE_CHECKING
from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship
from db import Base, engine, handle_db_error

if TYPE_CHECKING:
    from archive_model import Archive
    from signer_model import Signer

class Document(Base):
    __tablename__ = "document"

    doc_id: Mapped[int] = mapped_column(Integer, primary_key = True)
    sign_date: Mapped[date] = mapped_column(Date, nullable = False)
    doc_type: Mapped[str] = mapped_column(String, nullable = False)
    didgitalization: Mapped[bool] = mapped_column(Boolean, nullable = False)
    archive_id: Mapped[int] = mapped_column(Integer, ForeignKey("archive.archive_id"), nullable = False)

    archive: Mapped["Archive"] = relationship(back_populates = "documents")
    signers: Mapped[list["Signer"]] = relationship(secondary = "signer_document", back_populates = "documents")


def get_all_documents():
    with Session(engine) as session:
        try:
            stmt = select(Document).order_by(Document.doc_id)
            documents = session.scalars(stmt).all()
            return [(d.doc_id, d.sign_date, d.doc_type, d.didgitalization, d.archive_id)for d in documents]
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return []


def add_document(doc_id, sign_date, doc_type, didgitalization, archive_id):
    with Session(engine) as session:
        try:
            document = Document(
                doc_id=doc_id,
                sign_date=sign_date,
                doc_type=doc_type,
                didgitalization=didgitalization,
                archive_id=archive_id,
            )
            session.add(document)
            session.commit()
        except SQLAlchemyError as err:
            handle_db_error(err, session)


def update_document(doc_id, sign_date, doc_type, didgitalization, archive_id):
    with Session(engine) as session:
        try:
            document = session.get(Document, doc_id)
            if document is None:
                return 0
            document.sign_date = sign_date
            document.doc_type = doc_type
            document.didgitalization = didgitalization
            document.archive_id = archive_id
            session.commit()
            return 1
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return 0


def delete_document(doc_id):
    with Session(engine) as session:
        try:
            document = session.get(Document, doc_id)
            if document is None:
                return 0
            session.execute(
                delete(Base.metadata.tables["signer_document"]).where(
                    Base.metadata.tables["signer_document"].c.document_doc_id == doc_id
                )
            )
            session.delete(document)
            session.commit()
            return 1
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return 0