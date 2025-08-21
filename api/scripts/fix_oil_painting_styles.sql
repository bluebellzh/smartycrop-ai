-- Re-enable the oil-painting style
UPDATE styles 
SET is_active = true 
WHERE code = 'oil-painting';

-- Re-enable the impressionist template
UPDATE style_templates 
SET is_active = true 
WHERE style_id IN (SELECT id FROM styles WHERE code = 'oil-painting')
  AND code = 'impressionist';

-- Disable only the realistic template
UPDATE style_templates 
SET is_active = false 
WHERE style_id IN (SELECT id FROM styles WHERE code = 'oil-painting')
  AND code = 'realistic';