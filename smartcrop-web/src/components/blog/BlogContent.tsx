'use client'

import React from 'react'

interface BlogContentProps {
  content: string
}

export function BlogContent({ content }: BlogContentProps) {
  // Parse markdown content into structured elements
  const parseContent = (content: string) => {
    // Split by double newlines to get paragraphs/blocks
    const blocks = content.trim().split(/\n\n+/)
    const elements: React.ReactNode[] = []
    
    blocks.forEach((block, index) => {
      const trimmedBlock = block.trim()
      
      // Skip empty blocks
      if (!trimmedBlock) return
      
      // Headers
      if (trimmedBlock.startsWith('# ')) {
        elements.push(
          <h1 key={`h1-${index}`} className="text-3xl font-bold mt-8 mb-6 text-gray-900 dark:text-white">
            {trimmedBlock.slice(2)}
          </h1>
        )
        return
      }
      
      if (trimmedBlock.startsWith('## ')) {
        elements.push(
          <h2 key={`h2-${index}`} className="text-2xl font-bold mt-8 mb-4 text-gray-900 dark:text-white">
            {trimmedBlock.slice(3)}
          </h2>
        )
        return
      }
      
      if (trimmedBlock.startsWith('### ')) {
        elements.push(
          <h3 key={`h3-${index}`} className="text-xl font-semibold mt-6 mb-3 text-gray-900 dark:text-white">
            {trimmedBlock.slice(4)}
          </h3>
        )
        return
      }
      
      // Horizontal rule
      if (trimmedBlock === '---') {
        elements.push(
          <hr key={`hr-${index}`} className="my-8 border-gray-200 dark:border-gray-700" />
        )
        return
      }
      
      // Check if entire block is a list
      const lines = trimmedBlock.split('\n')
      const isListBlock = lines.every(line => 
        line.trim() === '' || line.startsWith('- ') || line.match(/^\d+\. /)
      )
      
      if (isListBlock) {
        const items = lines.filter(line => line.trim() !== '')
        if (items.length > 0) {
          const isOrdered = items[0].match(/^\d+\. /)
          const ListTag = isOrdered ? 'ol' : 'ul'
          
          elements.push(
            <ListTag key={`list-${index}`} className={`${isOrdered ? 'list-decimal' : 'list-disc'} space-y-2 mb-6 ml-6`}>
              {items.map((item, itemIndex) => {
                let content = isOrdered ? item.replace(/^\d+\. /, '') : item.slice(2)
                content = processInlineElements(content)
                return (
                  <li key={itemIndex} className="text-gray-600 dark:text-gray-300">
                    <span dangerouslySetInnerHTML={{ __html: content }} />
                  </li>
                )
              })}
            </ListTag>
          )
        }
        return
      }
      
      // Tables
      if (trimmedBlock.includes('|') && lines[0].includes('|')) {
        const tableLines = lines.filter(line => line.trim() !== '')
        const hasValidTable = tableLines.length >= 2 && tableLines[1].includes('|---')
        
        if (hasValidTable) {
          const headerRow = tableLines[0]
          const dataRows = tableLines.slice(2) // Skip header and separator
          
          const headers = headerRow.split('|').map(h => h.trim()).filter(h => h)
          
          elements.push(
            <div key={`table-${index}`} className="overflow-x-auto my-6">
              <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
                <thead className="bg-gray-50 dark:bg-gray-800">
                  <tr>
                    {headers.map((header, i) => (
                      <th key={i} className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                        {header}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="bg-white dark:bg-gray-900 divide-y divide-gray-200 dark:divide-gray-700">
                  {dataRows.map((row, rowIndex) => {
                    const cells = row.split('|').map(c => c.trim()).filter(c => c)
                    return (
                      <tr key={rowIndex}>
                        {cells.map((cell, cellIndex) => (
                          <td key={cellIndex} className="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-300">
                            {cell}
                          </td>
                        ))}
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )
          return
        }
      }
      
      // Bold numbered items that start a line
      const processedBlock = trimmedBlock.replace(/^(\*\*\d+\..+?\*\*)/gm, (match) => {
        return `<div class="font-semibold mb-2">${match}</div>`
      })
      
      // Regular paragraphs
      const processedContent = processInlineElements(processedBlock)
      elements.push(
        <p key={`p-${index}`} className="mb-4 text-gray-600 dark:text-gray-300 leading-relaxed" 
           dangerouslySetInnerHTML={{ __html: processedContent }} />
      )
    })
    
    return elements
  }
  
  // Process inline elements (bold, italic, links)
  const processInlineElements = (text: string) => {
    return text
      // Bold text
      .replace(/\*\*(.*?)\*\*/g, '<strong class="font-semibold text-gray-900 dark:text-white">$1</strong>')
      // Links
      .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" class="text-blue-600 dark:text-blue-400 hover:underline">$1</a>')
  }
  
  return (
    <div className="space-y-4">
      {parseContent(content)}
    </div>
  )
}