#!/usr/bin/env python3
"""
Compare Transcript Files

Compare Q4 vs Q1 earnings files to see structural differences.
"""

import sys
from pathlib import Path

# Add project root to path  
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def compare_transcript_files():
    """Compare different transcript files"""
    
    print("🔍 Comparing Transcript Files")
    print("=" * 70)
    
    try:
        from src.schemas.core.transcript.pdf_processor import PDFProcessor
        
        processor = PDFProcessor()
        
        # Compare Q4 2024 vs Q1 2025
        files_to_compare = [
            "20250226 - ET-E - SRPT - Sarepta Therapeutics Inc Q4 - 3 pages.pdf",  # Current
            "20250506 - ET-E - SRPT - Sarepta Therapeutics Inc Q1 - 4 pages.pdf"   # Comparison
        ]
        
        for filename in files_to_compare:
            file_path = project_root / "data/raw" / filename
            if not file_path.exists():
                print(f"❌ File not found: {filename}")
                continue
                
            print(f"\n📄 ANALYZING: {filename}")
            print("=" * 50)
            
            # Extract text
            raw_text, total_pages = processor.extract_pdf_text(str(file_path))
            print(f"  Stats: {len(raw_text):,} chars, {total_pages} pages")
            
            # Check for summary indicators
            summary_indicators = [
                'Edited version', 'Summary NEW', 'Outlook', 'Positives Negatives',
                'Bull case', 'Bear case', 'Key highlights'
            ]
            
            print(f"  📊 Summary indicators:")
            summary_count = 0
            for indicator in summary_indicators:
                count = raw_text.count(indicator)
                if count > 0:
                    pos = raw_text.find(indicator)
                    print(f"    ⚠️  '{indicator}': {count} times (pos {pos})")
                    summary_count += count
            
            if summary_count == 0:
                print(f"    ✅ No summary indicators found")
            
            # Check for transcript markers
            transcript_markers = [
                'Good afternoon', 'Thank you for joining', 'Operator',
                'Conference Call', 'Questions and Answers'
            ]
            
            print(f"  📞 Transcript markers:")
            transcript_count = 0
            for marker in transcript_markers:
                count = raw_text.count(marker)
                if count > 0:
                    pos = raw_text.find(marker)
                    print(f"    ✅ '{marker}': {count} times (pos {pos})")
                    transcript_count += count
            
            # Show first 300 characters
            print(f"  📝 First 300 chars:")
            first_300 = raw_text[:300].replace('\n', ' ')
            print(f"    {first_300}...")
            
            # Show document type assessment
            if summary_count > transcript_count:
                print(f"  🚨 LIKELY SUMMARY DOCUMENT (summary: {summary_count}, transcript: {transcript_count})")
            else:
                print(f"  ✅ LIKELY FULL TRANSCRIPT (summary: {summary_count}, transcript: {transcript_count})")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    compare_transcript_files()