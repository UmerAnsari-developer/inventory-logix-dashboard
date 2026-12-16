-- =============================================================================
-- InventoryLogix — pg_cron schedules for Data Feed Generation (5x/day)
-- Runs at 06:00, 10:00, 14:00, 18:00, 22:00 server time
-- Each run enqueues a job with chunk_size=20, run_number=1-5, max_per_product=1
-- =============================================================================

DO $$
DECLARE
    _has_pg_cron boolean;
BEGIN
    -- Check if pg_cron extension is available
    SELECT EXISTS (
        SELECT 1 FROM pg_available_extensions WHERE name = 'pg_cron'
    ) INTO _has_pg_cron;

    IF _has_pg_cron THEN
        CREATE EXTENSION IF NOT EXISTS pg_cron;

        -- Run 1: 06:00
        PERFORM cron.schedule('data-feed-run-1', '0 6 * * *',
            'SELECT job_queue_enqueue(''generate_data_feed'',
                jsonb_build_object(
                    ''chunk_size'', 20,
                    ''run_number'', 1,
                    ''max_per_product'', 1
                ),
                0,  -- priority
                3   -- max_attempts
            );');

        -- Run 2: 10:00
        PERFORM cron.schedule('data-feed-run-2', '0 10 * * *',
            'SELECT job_queue_enqueue(''generate_data_feed'',
                jsonb_build_object(
                    ''chunk_size'', 20,
                    ''run_number'', 2,
                    ''max_per_product'', 1
                ),
                0,
                3
            );');

        -- Run 3: 14:00
        PERFORM cron.schedule('data-feed-run-3', '0 14 * * *',
            'SELECT job_queue_enqueue(''generate_data_feed'',
                jsonb_build_object(
                    ''chunk_size'', 20,
                    ''run_number'', 3,
                    ''max_per_product'', 1
                ),
                0,
                3
            );');

        -- Run 4: 18:00
        PERFORM cron.schedule('data-feed-run-4', '0 18 * * *',
            'SELECT job_queue_enqueue(''generate_data_feed'',
                jsonb_build_object(
                    ''chunk_size'', 20,
                    ''run_number'', 4,
                    ''max_per_product'', 1
                ),
                0,
                3
            );');

        -- Run 5: 22:00
        PERFORM cron.schedule('data-feed-run-5', '0 22 * * *',
            'SELECT job_queue_enqueue(''generate_data_feed'',
                jsonb_build_object(
                    ''chunk_size'', 20,
                    ''run_number'', 5,
                    ''max_per_product'', 1
                ),
                0,
                3
            );');

        RAISE NOTICE 'Data feed pg_cron schedules created successfully (5 runs/day).';
    ELSE
        RAISE NOTICE 'pg_cron not available - data feed schedules skipped (enqueue jobs from external scheduler).';
    END IF;
EXCEPTION
    WHEN insufficient_privilege THEN
        RAISE NOTICE 'Insufficient privilege for pg_cron - data feed schedules skipped.';
END $$;