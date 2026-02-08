const fs = require('fs');
const pdf = require('pdf-parse');

async function analyzePDF(filepath) {
    console.log('Analyzing PDF:', filepath);
    console.log('='.repeat(80));
    
    const dataBuffer = fs.readFileSync(filepath);
    
    try {
        const data = await pdf(dataBuffer);
        
        console.log('\n📊 METADATA:');
        console.log('  Pages:', data.numpages);
        console.log('  Info:', JSON.stringify(data.info, null, 2));
        console.log('  Metadata:', data.metadata ? data.metadata.trim().substring(0, 200) : 'None');
        
        console.log('\n📝 TEXT EXTRACTION ANALYSIS:');
        console.log('  Total characters:', data.text.length);
        console.log('  Total lines:', data.text.split('\n').length);
        console.log('  Average chars/page:', Math.round(data.text.length / data.numpages));
        
        // Analyze text structure
        const lines = data.text.split('\n').filter(l => l.trim().length > 0);
        console.log('  Non-empty lines:', lines.length);
        console.log('  Average line length:', Math.round(data.text.length / lines.length));
        
        // Check for academic paper indicators
        const indicators = {
            'Abstract': data.text.includes('Abstract'),
            'Introduction': data.text.includes('Introduction'),
            'Conclusion': data.text.includes('Conclusion'),
            'References': data.text.includes('References'),
            'Figure': data.text.match(/Figure \d+/g)?.length || 0,
            'Table': data.text.match(/Table \d+/g)?.length || 0,
            'Section': data.text.match(/\d+\.\s+[A-Z]/g)?.length || 0
        };
        
        console.log('\n🎓 ACADEMIC PAPER INDICATORS:');
        Object.entries(indicators).forEach(([key, value]) => {
            console.log(`  ${key}: ${value}`);
        });
        
        // Sample first 500 chars
        console.log('\n📖 FIRST 500 CHARACTERS:');
        console.log(data.text.substring(0, 500));
        console.log('...\n');
        
        // Sample last 500 chars
        console.log('📖 LAST 500 CHARACTERS:');
        console.log('...');
        console.log(data.text.substring(data.text.length - 500));
        
        // Save full text to file
        const outputPath = '/vercel/sandbox/extracted_text.txt';
        fs.writeFileSync(outputPath, data.text);
        console.log(`\n✅ Full text saved to: ${outputPath}`);
        
        // Check for spacing issues
        const wordsWithoutSpaces = data.text.match(/[a-z][A-Z]/g)?.length || 0;
        console.log('\n⚠️  QUALITY CHECKS:');
        console.log('  Words concatenated (lowercase+uppercase):', wordsWithoutSpaces);
        console.log('  Ratio of newlines to text:', (data.text.split('\n').length / data.text.length * 100).toFixed(2) + '%');
        
        return data;
        
    } catch (error) {
        console.error('❌ ERROR:', error.message);
        throw error;
    }
}

// Run analysis
analyzePDF('/vercel/sandbox/uploads/2025.findings-naacl.114.pdf')
    .then(() => console.log('\n✅ Analysis complete'))
    .catch(err => {
        console.error('Failed:', err);
        process.exit(1);
    });
