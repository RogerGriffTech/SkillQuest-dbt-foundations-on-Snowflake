SELECT
    TRIM(bkg_id) AS booking_id,
    TRIM(flt_id) AS flight_id,
    TRIM(pax_id) AS passenger_id,
    CAST(bkg_ts AS TIMESTAMP_NTZ) AS booking_time,
    UPPER(TRIM(cabin)) AS cabin_class,
    CAST(tkt_price AS NUMBER(10,2)) AS ticket_price,
    UPPER(TRIM(bkg_status)) AS booking_status,
    UPPER(TRIM(channel)) AS booking_channel,
    loaded_at
FROM {{ source('raw', 'bookings') }}