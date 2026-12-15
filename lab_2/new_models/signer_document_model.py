import time
from sqlalchemy import ForeignKey, Integer, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Mapped, Session, mapped_column
from db import Base, engine, handle_db_error
from .document_model import Document
from .signer_model import Signer

class SignerDocument(Base):
    __tablename__ = "signer_document"

    signer_signer_id: Mapped[int] = mapped_column(Integer, ForeignKey("signer.signer_id"), primary_key = True)
    document_doc_id: Mapped[int] = mapped_column(Integer, ForeignKey("document.doc_id"), primary_key = True)


def get_all_links():
    start = time.perf_counter()
    with Session(engine) as session:
        try:
            stmt = (
                select(Signer.signer_id, Signer.fullname, Document.doc_id, Document.doc_type)
                .join(SignerDocument, SignerDocument.signer_signer_id == Signer.signer_id)
                .join(Document, Document.doc_id == SignerDocument.document_doc_id)
                .order_by(Document.doc_id, Signer.signer_id)
            )
            rows = session.execute(stmt).all()
            elapsed_ms = (time.perf_counter() - start) * 1000
            return [tuple(row) for row in rows], elapsed_ms
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return [], 0.0


def add_link(signer_id, doc_id):
    with Session(engine) as session:
        try:
            link = SignerDocument(
                signer_signer_id=signer_id,
                document_doc_id=doc_id,
            )
            session.add(link)
            session.commit()
        except SQLAlchemyError as err:
            handle_db_error(err, session)


def delete_link(signer_id, doc_id):
    with Session(engine) as session:
        try:
            link = session.get(SignerDocument, (signer_id, doc_id))
            if link is None:
                return False
            session.delete(link)
            session.commit()
            return True
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return False