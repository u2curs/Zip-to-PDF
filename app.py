import streamlit as st
import zipfile
from PIL import Image
import io
import re

# Set page config for mobile viewing
st.set_page_config(page_title="ZIP to PDF Converter", page_icon="📄", layout="centered")

# Natural sorting function to ensure 2.jpg comes before 10.jpg
def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

st.title("⚡ ZIP to PDF Converter")
st.markdown("Upload a ZIP file of images. The tool will sort them numerically and merge them into a single PDF.")

uploaded_file = st.file_uploader("Upload your ZIP file", type=["zip"])

if uploaded_file is not None:
    if st.button("Convert to PDF", type="primary"):
        with st.spinner("Extracting and processing images in memory..."):
            try:
                with zipfile.ZipFile(uploaded_file, 'r') as z:
                    # Filter out directories and non-image files
                    valid_extensions = ('.png', '.jpg', '.jpeg', '.webp', '.bmp')
                    image_files = [f for f in z.namelist() if f.lower().endswith(valid_extensions)]
                    
                    if not image_files:
                        st.error("No valid images found in the ZIP.")
                    else:
                        # Sort files naturally
                        image_files.sort(key=natural_sort_key)
                        
                        images = []
                        for img_name in image_files:
                            try:
                                with z.open(img_name) as file:
                                    img = Image.open(file).convert('RGB')
                                    images.append(img)
                            except Exception:
                                pass # Skip corrupted images silently
                        
                        if images:
                            st.info(f"Successfully processed {len(images)} images. Building PDF...")
                            
                            # Compile PDF in RAM
                            pdf_bytes = io.BytesIO()
                            images[0].save(
                                pdf_bytes, 
                                format='PDF', 
                                save_all=True, 
                                append_images=images[1:],
                                resolution=100.0
                            )
                            pdf_bytes.seek(0)
                            
                            st.success("✅ PDF Conversion Complete!")
                            
                            # Provide the Download Button
                            st.download_button(
                                label="📥 Download PDF",
                                data=pdf_bytes,
                                file_name="converted_comic.pdf",
                                mime="application/pdf"
                            )
                        else:
                            st.error("Failed to read the images inside the ZIP.")
                            
            except zipfile.BadZipFile:
                st.error("The uploaded file is not a valid ZIP archive.")
            except Exception as e:
                st.error(f"An error occurred: {e}")
