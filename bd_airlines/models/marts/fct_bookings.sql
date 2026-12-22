SELECT
    -- Booking attributes
    b.booking_id,
    b.flight_id,
    b.passenger_id,
    b.booking_time,
    b.cabin_class,
    b.ticket_price,
    b.booking_status,
    b.booking_channel,

    -- Flight attributes
    f.flight_number,
    f.origin_airport,
    f.destination_airport,
    f.departure_time,
    f.arrival_time,
    f.aircraft_type,
    f.seat_capacity,
    f.flight_status,

    -- Derived business metrics
    CONCAT(f.origin_airport, ' - ', f.destination_airport) AS route,

    DATEDIFF(
        minute, f.departure_time, f.arrival_time
    ) AS flight_duration_minutes,

    FLOOR(
        DATEDIFF(second, b.booking_time, f.departure_time) / 86400
    ) AS booking_lead_time_days,

    CASE
        WHEN b.booking_status = 'CONFIRMED' THEN 1
        ELSE 0
    END AS is_confirmed,

    CASE
        WHEN b.booking_status = 'CANCELLED' THEN 1
        ELSE 0
    END AS is_cancelled,

    CASE
        WHEN b.booking_status = 'PENDING' THEN 1
        ELSE 0
    END AS is_pending,

    CASE
        WHEN b.booking_status = 'CONFIRMED' THEN b.ticket_price
        ELSE 0
    END AS confirmed_ticket_value

FROM {{ ref('stg_bookings') }} b
INNER JOIN {{ ref('stg_flights') }} f
    ON b.flight_id = f.flight_id