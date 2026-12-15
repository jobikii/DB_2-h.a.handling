import time
from datetime import timedelta
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from db import engine, handle_db_error
from .archive_model import Archive
from .document_model import Document
from .signer_document_model import SignerDocument
from .signer_model import Signer


def search_documents(date_from, date_to, doc_type_pattern, digitalized, limit):
    with Session(engine) as session:
        try:
            start = time.perf_counter()
            stmt = (
                select(
                    Document.doc_id,
                    Document.sign_date,
                    Document.doc_type,
                    Document.didgitalization,
                    Archive.archive_id,
                    Archive.adress,
                )
                .join(Archive, Archive.archive_id == Document.archive_id)
                .where(Document.doc_type.ilike(doc_type_pattern))
            )

            if date_from is not None:
                stmt = stmt.where(Document.sign_date >= date_from)
            if date_to is not None:
                stmt = stmt.where(Document.sign_date < date_to + timedelta(days=1))
            if digitalized is not None:
                stmt = stmt.where(Document.didgitalization == digitalized)

            stmt = stmt.order_by(Document.sign_date).limit(limit)

            rows = [tuple(row) for row in session.execute(stmt).all()]
            elapsed_ms = (time.perf_counter() - start) * 1000
            return rows, elapsed_ms
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return [], 0.0


def search_archives_with_counts(ownership_pattern, min_docs):
    with Session(engine) as session:
        try:
            start = time.perf_counter()
            doc_count = func.count(Document.doc_id).label("doc_count")
            stmt = (
                select(Archive.archive_id, Archive.adress, Archive.ownership, doc_count)
                .outerjoin(Document, Document.archive_id == Archive.archive_id)
                .where(Archive.ownership.ilike(ownership_pattern))
                .group_by(Archive.archive_id, Archive.adress, Archive.ownership)
                .having(doc_count >= min_docs)
                .order_by(doc_count.desc(), Archive.archive_id)
            )

            rows = [tuple(row) for row in session.execute(stmt).all()]
            elapsed_ms = (time.perf_counter() - start) * 1000
            return rows, elapsed_ms
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return [], 0.0


def search_signers(name_pattern, role_pattern):
    with Session(engine) as session:
        try:
            start = time.perf_counter()
            doc_count = func.count(SignerDocument.document_doc_id).label("doc_count")
            stmt = (
                select(Signer.signer_id, Signer.fullname, Signer.signer_role, doc_count)
                .outerjoin(
                    SignerDocument,
                    SignerDocument.signer_signer_id == Signer.signer_id,
                )
                .where(
                    Signer.fullname.ilike(name_pattern),
                    Signer.signer_role.ilike(role_pattern),
                )
                .group_by(Signer.signer_id, Signer.fullname, Signer.signer_role)
                .order_by(Signer.fullname)
            )

            rows = [tuple(row) for row in session.execute(stmt).all()]
            elapsed_ms = (time.perf_counter() - start) * 1000
            return rows, elapsed_ms
        except SQLAlchemyError as err:
            handle_db_error(err, session)
            return [], 0.0