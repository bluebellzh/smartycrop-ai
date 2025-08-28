const sharp = require('sharp');
const fs = require('fs').promises;
const path = require('path');

async function convertToWebP(inputPath, outputPath) {
  try {
    const stats = await fs.stat(inputPath);
    const fileSizeInMB = stats.size / (1024 * 1024);
    
    // Adjust quality based on file size
    let quality = 90;
    if (fileSizeInMB > 1) {
      quality = 85;
    }
    if (fileSizeInMB > 2) {
      quality = 80;
    }
    
    await sharp(inputPath)
      .webp({ quality })
      .toFile(outputPath);
    
    const newStats = await fs.stat(outputPath);
    const reduction = ((stats.size - newStats.size) / stats.size * 100).toFixed(1);
    
    console.log(`✓ ${path.basename(inputPath)} → ${path.basename(outputPath)} (${reduction}% smaller)`);
    
    return { original: stats.size, optimized: newStats.size };
  } catch (error) {
    console.error(`✗ Failed to convert ${inputPath}:`, error.message);
    return null;
  }
}

async function findImages(dir) {
  const files = [];
  const items = await fs.readdir(dir, { withFileTypes: true });
  
  for (const item of items) {
    const fullPath = path.join(dir, item.name);
    if (item.isDirectory()) {
      files.push(...await findImages(fullPath));
    } else if (/\.(jpg|jpeg|png)$/i.test(item.name)) {
      files.push(fullPath);
    }
  }
  
  return files;
}

async function main() {
  const imagesDir = path.join(__dirname, '..', 'public', 'images');
  console.log('🔍 Searching for images in:', imagesDir);
  
  const images = await findImages(imagesDir);
  console.log(`📸 Found ${images.length} images to convert\n`);
  
  let totalOriginal = 0;
  let totalOptimized = 0;
  let converted = 0;
  
  for (const imagePath of images) {
    const webpPath = imagePath.replace(/\.(jpg|jpeg|png)$/i, '.webp');
    
    // Check if WebP already exists
    try {
      await fs.access(webpPath);
      console.log(`⏭️  ${path.basename(webpPath)} already exists, skipping`);
      continue;
    } catch {
      // File doesn't exist, proceed with conversion
    }
    
    const result = await convertToWebP(imagePath, webpPath);
    if (result) {
      totalOriginal += result.original;
      totalOptimized += result.optimized;
      converted++;
    }
  }
  
  if (converted > 0) {
    const totalReduction = ((totalOriginal - totalOptimized) / totalOriginal * 100).toFixed(1);
    const savedMB = ((totalOriginal - totalOptimized) / (1024 * 1024)).toFixed(2);
    
    console.log('\n✨ Conversion Complete!');
    console.log(`📊 Converted ${converted} images`);
    console.log(`💾 Total size reduction: ${totalReduction}% (saved ${savedMB} MB)`);
    console.log(`📁 Original total: ${(totalOriginal / (1024 * 1024)).toFixed(2)} MB`);
    console.log(`📁 Optimized total: ${(totalOptimized / (1024 * 1024)).toFixed(2)} MB`);
  } else {
    console.log('\n✅ All images already converted to WebP!');
  }
  
  // Option to delete original files (commented out for safety)
  console.log('\n💡 To delete original files and save space, uncomment the deletion code in the script');
  // console.log('\n🗑️ Deleting original files...');
  // for (const imagePath of images) {
  //   const webpPath = imagePath.replace(/\.(jpg|jpeg|png)$/i, '.webp');
  //   try {
  //     await fs.access(webpPath);
  //     await fs.unlink(imagePath);
  //     console.log(`🗑️ Deleted ${path.basename(imagePath)}`);
  //   } catch {
  //     // WebP doesn't exist, keep original
  //   }
  // }
}

main().catch(console.error);