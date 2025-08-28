const fs = require('fs').promises;
const path = require('path');

// Files and their specific replacements
const filesToUpdate = [
  {
    path: '/src/app/templates/enhanced-page.tsx',
    replacements: [
      { from: '/images/templates/${styleCode}/${templateCode}/preview.jpg', to: '/images/templates/${styleCode}/${templateCode}/preview.webp' }
    ]
  },
  {
    path: '/src/components/marketing/IconGridDemo-enhanced.tsx',
    replacements: [
      { from: '/images/demo-grids/emoji-grid-1.png', to: '/images/demo-grids/emoji-grid-1.webp' },
      { from: '/images/demo-grids/ui-icons-grid.png', to: '/images/demo-grids/ui-icons-grid.webp' }
    ]
  },
  {
    path: '/src/components/marketing/StyleComparisonDemo.tsx',
    replacements: [
      { from: '/images/portrait-before.png', to: '/images/portrait-before.webp' },
      { from: '/images/portrait-after.png', to: '/images/portrait-after.webp' }
    ]
  },
  {
    path: '/src/components/marketing/ModeShowcase.tsx',
    replacements: [
      { from: '.png', to: '.webp' },
      { from: '.jpg', to: '.webp' }
    ]
  }
];

async function updateFile(fileInfo) {
  const fullPath = path.join(__dirname, '..', fileInfo.path);
  
  try {
    let content = await fs.readFile(fullPath, 'utf8');
    let updated = false;
    
    for (const replacement of fileInfo.replacements) {
      if (content.includes(replacement.from)) {
        content = content.replace(new RegExp(replacement.from.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), replacement.to);
        updated = true;
        console.log(`  ✓ Replaced: ${replacement.from} → ${replacement.to}`);
      }
    }
    
    if (updated) {
      await fs.writeFile(fullPath, content, 'utf8');
      return true;
    }
    
    return false;
  } catch (error) {
    if (error.code === 'ENOENT') {
      console.log(`  ⏭️ File not found: ${fileInfo.path}`);
    } else {
      console.error(`  ✗ Error: ${error.message}`);
    }
    return false;
  }
}

async function main() {
  console.log('🔄 Updating remaining image references to WebP...\n');
  
  let updatedCount = 0;
  
  for (const fileInfo of filesToUpdate) {
    console.log(`📄 Processing: ${fileInfo.path}`);
    const wasUpdated = await updateFile(fileInfo);
    
    if (wasUpdated) {
      updatedCount++;
      console.log(`  ✅ File updated\n`);
    } else {
      console.log(`  ⏭️ No changes needed\n`);
    }
  }
  
  console.log('✨ Update Complete!');
  console.log(`📊 Updated ${updatedCount} files`);
}

main().catch(console.error);