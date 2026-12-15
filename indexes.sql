CREATE INDEX idx_document_doc_id ON
public.document USING BTREE (doc_id);

CREATE INDEX idx_document_sign_date ON
public.document USING BRIN (sign_date);