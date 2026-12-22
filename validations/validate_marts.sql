USE ROLE BD_AIRLINES_DBT_ROLE;
USE SECONDARY ROLES NONE;
USE WAREHOUSE BD_AIRLINES_WH;
USE DATABASE BD_AIRLINES;
USE SCHEMA MARTS;

-- Validate booking identifier preservation

SELECT
    'MISSING_BOOKINGS' AS validation_check,
    COUNT(*) AS invalid_records
FROM BD_AIRLINES.STAGING.STG_BOOKINGS s
WHERE NOT EXISTS (
    SELECT 1
    FROM BD_AIRLINES.MARTS.FCT_BOOKINGS f
    WHERE f.booking_id = s.booking_id
)

UNION ALL

SELECT
    'UNEXPECTED_BOOKINGS',
    COUNT(*)
FROM BD_AIRLINES.MARTS.FCT_BOOKINGS f
WHERE NOT EXISTS (
    SELECT 1
    FROM BD_AIRLINES.STAGING.STG_BOOKINGS s
    WHERE s.booking_id = f.booking_id
);

-- Validate booking status flags

SELECT
    'INVALID_FLAG_COMBINATION' AS validation_check,
    COUNT(*) AS invalid_records
FROM FCT_BOOKINGS
WHERE is_confirmed + is_cancelled + is_pending != 1

UNION ALL

SELECT
    'INCORRECT_CONFIRMED_FLAG',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE is_confirmed != IFF(booking_status = 'CONFIRMED', 1, 0)

UNION ALL

SELECT
    'INCORRECT_CANCELLED_FLAG',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE is_cancelled != IFF(booking_status = 'CANCELLED', 1, 0)

UNION ALL

SELECT
    'INCORRECT_PENDING_FLAG',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE is_pending != IFF(booking_status = 'PENDING', 1, 0);

-- Validate confirmed ticket value calculations

SELECT
    'INCORRECT_CONFIRMED_TICKET_VALUE' AS validation_check,
    COUNT(*) AS invalid_records
FROM FCT_BOOKINGS
WHERE confirmed_ticket_value IS DISTINCT FROM
    IFF(booking_status = 'CONFIRMED', ticket_price, 0);

    -- Reconcile confirmed ticket values by cabin class

SELECT
    'STAGING' AS data_layer,
    cabin_class,
    COUNT(*) AS confirmed_bookings,
    SUM(ticket_price) AS confirmed_ticket_value
FROM BD_AIRLINES.STAGING.STG_BOOKINGS
WHERE booking_status = 'CONFIRMED'
GROUP BY cabin_class

UNION ALL

SELECT
    'MARTS',
    cabin_class,
    SUM(is_confirmed),
    SUM(confirmed_ticket_value)
FROM FCT_BOOKINGS
GROUP BY cabin_class

ORDER BY cabin_class, data_layer;

-- Validate derived business metrics

SELECT
    'INVALID_ROUTE' AS validation_check,
    COUNT(*) AS invalid_records
FROM FCT_BOOKINGS
WHERE route IS DISTINCT FROM
    CONCAT(origin_airport, ' - ', destination_airport)

UNION ALL

SELECT
    'INVALID_FLIGHT_DURATION',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE flight_duration_minutes <= 0
   OR flight_duration_minutes !=
      DATEDIFF(minute, departure_time, arrival_time)

UNION ALL

SELECT
    'INVALID_BOOKING_LEAD_TIME',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE booking_lead_time_days < 0
   OR booking_lead_time_days !=
      FLOOR(DATEDIFF(second, booking_time, departure_time) / 86400)

UNION ALL

SELECT
    'INVALID_SEAT_CAPACITY',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE seat_capacity IS NULL
   OR seat_capacity <= 0

UNION ALL

SELECT
    'CONFIRMED_BOOKING_ON_CANCELLED_FLIGHT',
    COUNT(*)
FROM FCT_BOOKINGS
WHERE flight_status = 'CANCELLED'
  AND is_confirmed = 1;


  -- Business questions
  SELECT
    route,
    COUNT(*) AS total_bookings,
    SUM(is_confirmed) AS confirmed_bookings,
    SUM(confirmed_ticket_value) AS confirmed_ticket_value,
    ROUND(AVG(is_cancelled) * 100, 2) AS cancellation_rate_pct
FROM FCT_BOOKINGS
GROUP BY route
ORDER BY confirmed_ticket_value DESC
LIMIT 10;

SELECT
    booking_channel,
    COUNT(*) AS total_bookings,
    SUM(is_confirmed) AS confirmed_bookings,
    SUM(is_cancelled) AS cancelled_bookings,
    ROUND(AVG(is_cancelled) * 100, 2) AS cancellation_rate_pct,
    SUM(confirmed_ticket_value) AS confirmed_ticket_value
FROM FCT_BOOKINGS
GROUP BY booking_channel
ORDER BY confirmed_ticket_value DESC;

SELECT
    cabin_class,
    COUNT(*) AS confirmed_bookings,
    MIN(booking_lead_time_days) AS minimum_lead_time,
    ROUND(AVG(booking_lead_time_days), 2) AS average_lead_time,
    MAX(booking_lead_time_days) AS maximum_lead_time
FROM FCT_BOOKINGS
WHERE is_confirmed = 1
GROUP BY cabin_class
ORDER BY average_lead_time DESC;