import pymupdf
from phase0.settings import DATA

doc = pymupdf.open(str(DATA / "raw" / "e14_r14_e15_s3gen2_ug_ja.pdf")) # open a document
out = open(str(DATA / "raw" / "output.txt"), "wb") # create a text output
for page in doc: # iterate the document pages
    text = page.get_text().encode("utf8") # get plain text (is in UTF-8)
    out.write(text) # write text of page
    out.write(bytes((12,))) # write page delimiter (form feed 0x0C)
out.close()
doc.close()