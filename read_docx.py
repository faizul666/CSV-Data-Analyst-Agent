import zipfile
import xml.etree.ElementTree as ET

def extract_text_from_docx(docx_path):
    text = []
    try:
        with zipfile.ZipFile(docx_path) as docx:
            xml_content = docx.read('word/document.xml')
            tree = ET.XML(xml_content)
            namespace = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            for paragraph in tree.iterfind('.//w:p', namespace):
                t_texts = [node.text for node in paragraph.iterfind('.//w:t', namespace) if node.text]
                if t_texts:
                    text.append(''.join(t_texts))
                else:
                    text.append('')
    except Exception as e:
        print(f"Error: {e}")
    return '\n'.join(text)

if __name__ == '__main__':
    text = extract_text_from_docx('CSV_Analyst_Agent_PRD.docx')
    with open('PRD_extracted.txt', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Extraction successful.")
