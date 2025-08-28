const fs = require('fs').promises;
const path = require('path');

async function updateImageReferences(filePath) {
  try {
    let content = await fs.readFile(filePath, 'utf8');
    let updated = false;
    
    // Pattern to match image paths
    const patterns = [
      // Match src="/images/...jpg|png"
      /src="(\/images\/[^"]+\.(jpg|jpeg|png))"/g,
      // Match src='/images/...jpg|png'
      /src='(\/images\/[^']+\.(jpg|jpeg|png))'/g,
      // Match image: '/images/...jpg|png'
      /image:\s*['"]?(\/images\/[^'"\s]+\.(jpg|jpeg|png))['"]?/g,
      // Match loc with images
      /loc:\s*`\${baseUrl}(\/images\/[^`]+\.(jpg|jpeg|png))`/g,
      // Match preview_image_url or similar
      /_url:\s*['"`]?(\/images\/[^'"`\s]+\.(jpg|jpeg|png))['"`]?/g,
    ];
    
    for (const pattern of patterns) {
      const matches = content.match(pattern);
      if (matches) {
        for (const match of matches) {
          // Extract the actual image path
          const imagePathMatch = match.match(/\/images\/[^'"` ]+\.(jpg|jpeg|png)/);
          if (imagePathMatch) {
            const originalPath = imagePathMatch[0];
            const webpPath = originalPath.replace(/\.(jpg|jpeg|png)$/i, '.webp');
            
            // Check if WebP file exists
            const fullWebpPath = path.join(__dirname, '..', 'public', webpPath);
            try {
              await fs.access(fullWebpPath);
              // WebP exists, update the reference
              const newMatch = match.replace(originalPath, webpPath);
              content = content.replace(match, newMatch);
              updated = true;
              console.log(`  ✓ Updated: ${originalPath} → ${webpPath}`);
            } catch {
              // WebP doesn't exist, keep original
              console.log(`  ⏭️ Keeping original (no WebP): ${originalPath}`);
            }
          }
        }
      }
    }
    
    if (updated) {
      await fs.writeFile(filePath, content, 'utf8');
      return true;
    }
    
    return false;
  } catch (error) {
    console.error(`✗ Error processing ${filePath}:`, error.message);
    return false;
  }
}

async function findSourceFiles(dir, extensions = ['.tsx', '.ts', '.jsx', '.js']) {
  const files = [];
  const items = await fs.readdir(dir, { withFileTypes: true });
  
  for (const item of items) {
    const fullPath = path.join(dir, item.name);
    
    // Skip node_modules and .next directories
    if (item.isDirectory() && !['node_modules', '.next', '.git'].includes(item.name)) {
      files.push(...await findSourceFiles(fullPath, extensions));
    } else if (item.isFile() && extensions.some(ext => item.name.endsWith(ext))) {
      files.push(fullPath);
    }
  }
  
  return files;
}

async function main() {
  console.log('🔍 Searching for source files to update...\n');
  
  const srcDir = path.join(__dirname, '..', 'src');
  const files = await findSourceFiles(srcDir);
  
  console.log(`📝 Found ${files.length} source files\n`);
  
  let updatedCount = 0;
  
  for (const file of files) {
    const relativePath = path.relative(path.join(__dirname, '..'), file);
    
    // Check if file contains image references
    const content = await fs.readFile(file, 'utf8');
    if (content.includes('/images/')) {
      console.log(`📄 Processing: ${relativePath}`);
      const wasUpdated = await updateImageReferences(file);
      
      if (wasUpdated) {
        updatedCount++;
        console.log(`  ✅ File updated\n`);
      } else {
        console.log(`  ⏭️ No changes needed\n`);
      }
    }
  }
  
  console.log('\n✨ Update Complete!');
  console.log(`📊 Updated ${updatedCount} files with WebP references`);
  
  if (updatedCount > 0) {
    console.log('\n⚠️  Important: Please review the changes and test your application');
    console.log('💡 The original images are still available as fallback');
  }
}

main().catch(console.error);