TRUNCATE TABLE rules;
INSERT INTO rules (id, name, type, expression, active, description)
VALUES
    ('11111111-1111-1111-1111-111111111111', 'High amount rule', 'THRESHOLD', 'amount > 1000.0', true, 'Пометить как подозрительную транзакцию при сумме выше 1000'),
    ('22222222-2222-2222-2222-222222222222', 'Suspicious country rule', 'PATTERN', 'location == ''Berlin'' ? true : false', true, 'Пометить транзакцию, если страна отправителя Россия');
