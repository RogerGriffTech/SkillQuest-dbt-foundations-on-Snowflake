SELECT
    TRIM(flt_id) AS flight_id,
    TRIM(flt_num) AS flight_number,
    UPPER(TRIM(origin)) AS origin_airport,
    UPPER(TRIM(dest)) AS destination_airport,
    CAST(dep_ts AS TIMESTAMP_NTZ) AS departure_time,
    CAST(arr_ts AS TIMESTAMP_NTZ) AS arrival_time,
    UPPER(TRIM(aircraft)) AS aircraft_type,
    CAST(seat_cap AS INTEGER) AS seat_capacity,
    UPPER(TRIM(flt_status)) AS flight_status,
    loaded_at
FROM {{ source('raw', 'flights') }}