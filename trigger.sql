CREATE OR REPLACE FUNCTION archive_changemanag_f()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    v_doc_id integer;
    i integer := 0;
    doc_cur CURSOR (p_archive_id integer) FOR
        SELECT doc_id FROM public.document WHERE archive_id = p_archive_id;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF OLD.archive_id = -1 AND (
            NEW.archive_id IS DISTINCT FROM OLD.archive_id OR
            NEW.adress IS DISTINCT FROM OLD.adress OR
            NEW.public_state IS DISTINCT FROM OLD.public_state OR
            NEW.ownership IS DISTINCT FROM OLD.ownership
        ) THEN
            RAISE EXCEPTION 'no changes to system archive';
        END IF;
        RETURN NEW;


    ELSIF TG_OP = 'DELETE' THEN
        IF OLD.archive_id = -1 THEN
            RAISE EXCEPTION 'no changes to system archive';
        END IF;

	OPEN doc_cur(OLD.archive_id);
		LOOP
			FETCH doc_cur INTO v_doc_id;
			EXIT WHEN NOT FOUND;
			BEGIN
                UPDATE public.document
                SET archive_id = -1
                WHERE doc_id = v_doc_id;
                i := i + 1;
            EXCEPTION
                WHEN foreign_key_violation THEN RAISE EXCEPTION 'system archive no_archive not found';
            END;
        END LOOP;
        CLOSE doc_cur;

        RAISE NOTICE '% document(s) (archive_id=%) transferred to no_archive', i, OLD.archive_id;
        RETURN OLD;
    END IF;
END;
$$;

CREATE OR REPLACE TRIGGER trg_archive_before_ud
BEFORE UPDATE OR DELETE ON public.archive
FOR EACH ROW EXECUTE FUNCTION archive_changemanag_f();
