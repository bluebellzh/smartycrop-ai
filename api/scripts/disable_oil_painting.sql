-- Disable the oil-painting style
UPDATE styles 
SET is_active = false 
WHERE code = 'oil-painting';

-- Also disable all oil-painting templates
UPDATE style_templates 
SET is_active = false 
WHERE style_id IN (SELECT id FROM styles WHERE code = 'oil-painting');