-- SQL-frågor för analys av iOS-databaser.
-- Tid i iOS räknas från 2001-01-01. 978307200 = sekunder mellan 1970-01-01 och 2001-01-01.

-- ===== Meddelanden (sms.db) =====

-- 1. Alla meddelanden i tidsordning med kontakt och riktning
SELECT
    datetime(m.date / 1000000000 + 978307200, 'unixepoch', 'localtime') AS tid,
    CASE m.is_from_me WHEN 1 THEN 'Skickat' ELSE 'Mottaget' END AS riktning,
    h.id AS kontakt,
    m.text
FROM message AS m
LEFT JOIN handle AS h ON h.ROWID = m.handle_id
ORDER BY m.date;

-- 2. Antal meddelanden per kontakt, flest först
SELECT h.id AS kontakt, COUNT(*) AS antal
FROM message AS m
JOIN handle AS h ON h.ROWID = m.handle_id
GROUP BY h.id
ORDER BY antal DESC;

-- 3. Meddelanden som innehåller ett visst ord
SELECT m.ROWID, h.id AS kontakt, m.text
FROM message AS m
LEFT JOIN handle AS h ON h.ROWID = m.handle_id
WHERE m.text LIKE '%kod%';

-- 4. Meddelanden inom ett tidsintervall
SELECT datetime(m.date / 1000000000 + 978307200, 'unixepoch', 'localtime') AS tid, m.text
FROM message AS m
WHERE datetime(m.date / 1000000000 + 978307200, 'unixepoch')
      BETWEEN '2026-12-01' AND '2026-12-03';

-- ===== Samtalshistorik (CallHistory.storedata) =====

-- 5. Alla samtal med längd och riktning (ZDATE är i sekunder sedan 2001-01-01)
SELECT
    datetime(ZDATE + 978307200, 'unixepoch', 'localtime') AS tid,
    ZADDRESS AS nummer,
    CASE ZORIGINATED WHEN 1 THEN 'Utgående' ELSE 'Inkommande' END AS riktning,
    CASE ZANSWERED WHEN 1 THEN 'Besvarat' ELSE 'Ej besvarat' END AS status,
    ROUND(ZDURATION) AS sekunder
FROM ZCALLRECORD
ORDER BY ZDATE;

-- 6. Samtal längre än 60 sekunder, längst först
SELECT ZADDRESS AS nummer, ROUND(ZDURATION) AS sekunder
FROM ZCALLRECORD
WHERE ZDURATION > 60
ORDER BY ZDURATION DESC;
