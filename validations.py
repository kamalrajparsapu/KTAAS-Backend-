import os
from PIL import Image  

def azure_document_intelligence_image_validate(file_path):  
    # Max file size in bytes (4MB)  
    max_file_size = 4 * 1024 * 1024  
  
    # Min and max dimensions in pixels  
    min_dimension = 50  
    max_dimension = 4200  
  
    # Check file size  
    file_size = os.path.getsize(file_path)  
    if file_size > max_file_size:  
        return False, "File size is larger than 4MB."  
  
    # Open image and check dimensions  
    with Image.open(file_path) as img:  
        width, height = img.size  
        if width < min_dimension or height < min_dimension:  
            return False, "Image dimensions are less than 50x50."  
        if width > max_dimension or height > max_dimension:  
            return False, "Image dimensions are greater than 4200x4200."  
  
    return True, "Image is valid."  