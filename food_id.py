"""Image Recognition: Hansen Durand"""
import numpy as np
from PIL import Image

# Helper function.
def HSV_formula(red_RGB, green_RGB, blue_RGB):
    '''This helper function converts a pixel's RGB value, and returns the Hue, Saturation and Value values'''
# Divde each RGB value by 255, and assign them to variables.    
    r = red_RGB/255
    g = green_RGB/255
    b = blue_RGB/255
# Find the maximum and minimum of the variables.
    M = max(r, g, b)
    m = min(r, g, b)
# Assign the maximum to the Value.
    V = M
# If the maximum is 0, then the saturation is 0.
    if M == 0:
        S = 0
# If the maximum is nonzero, then the saturation is the maximum minus minimum divded by the maximum.
    elif M > 0:
        S = (M-m)/M
# Use the Hue Angle Formulas to find Hue.
    if M-m == 0:
        H = 0
    elif M == r:
        H = 60 * (((g-b)/(M-m))%6)
    elif M == g:
        H = 60 * (((b-r)/(M-m))+2)
    elif M == b:
        H = 60 * (((r-g)/(M-m))+4)
# If H is negative, add 360 to get the coterminal angle.
    if H < 0:
        H = H + 360 
# Return the Hue, Saturation and Value.
    return H, S, V

# Create a function `classify_pixel` with input parameters of red RGB value, green RGB value, blue RGB value.
def classify_pixel(red_RGB, green_RGB, blue_RGB):
    '''
    The classify_pixel function, which takes three parameters, classifies a pixel into a 
    color category based on its HSV values.
    Parameters:
    red_RGB: The red intensity value of the pixel.
    green_RGB: The green intensity value of the pixel.
    blue_RGB: The blue intensity value of the pixel.
    Returns:
    The color category the pixel belongs to 
    (Black, White, Gray, Brown, Pink, Red, Orange, Yellow, Green, Blue, or Purple). 
    '''
# Call the HSV_formula.
    H, S, V = HSV_formula(red_RGB, green_RGB, blue_RGB)
# If the pixel falls in the Black range, classify it as Blac 
    if V<=0.15:
        pixel_RGB = 'Black'
# If the pixel falls in the White range, classify it as Whit    
    elif S<=0.15 and 0.85<=V<=1:
        pixel_RGB = 'White'
# If the pixel falls in the Gray range, classify it as Gray.
    elif S<=0.15 and 0.15<V<0.85:
        pixel_RGB = 'Gray'      
# If the pixel falls in the Brown range, classify it as Brown.
    elif 0.30<=S<=1 and 0.15<V<=0.65 and 10<=H<=40:
        pixel_RGB = 'Brown'
# If the pixel falls in the Pink range, classify it as Pink.
    elif 0.15<S<=0.65 and 0.70<V<=1 and (315<=H<360 or 0<=H<=15):
        pixel_RGB = 'Pink'
# If the pixel falls in the Red range, classify it as Red.
    elif 0.30<=S<=1 and 0.15<V<=1 and (345<=H<360 or 0<=H<15):
        pixel_RGB = 'Red'     
# If the pixel falls in the Orange range, classify it as Orange.
    elif 0.30<=S<=1 and 0.65<V<=1 and 15<=H<=40:
        pixel_RGB = 'Orange'
# If the pixel falls in the Yellow range, classify it as Yellow.
    elif 0.25<=S<=1 and 0.40<V<=1 and 40<H<=70:
        pixel_RGB = 'Yellow'
# If the pixel falls in the Green range, classify it as Green.
    elif 0.20<=S<=1 and 0.15<V<=1 and 70<H<=165:
        pixel_RGB = 'Green'
# If the pixel falls in the Blue range, classify it as Blue.
    elif 0.20<=S<=1 and 0.15<V<=1 and 165<H<=255:
        pixel_RGB = 'Blue'
# If the pixel falls in the Purple range, classify it as Purple.
    elif 0.20<=S<=1 and 0.15<V<=1 and 255<H<345:
        pixel_RGB = 'Purple'
# If the pixel doesn’t fit into one of the categories above, then classify it as Gray.
    else:
        pixel_RGB = 'Gray'
# Return the name of the category that the pixel was classified as.
    return pixel_RGB
    
# Create a function `identify_foods` with input parameters red, green, and blue.
def identify_foods(red, green, blue):
    '''   
    The identify_foods function, which takes three parameters, identifies and counts the number 
    of pixels belonging to each food category in an image based on their RGB values.
    Parameters:
    red: A 2D array containing the red color channel values for each pixel in the image.
    green: A 2D array containing the green color channel values for each pixel in the image.
    blue: A 2D array containing the blue color channel values for each pixel in the image.
    Returns: 
    A dictionary containing the pixel counts for each category.
    '''
# Create a count for each of the food categories and start each count at 0.
    steak_count = 0
    rice_count = 0
    apple_count = 0
    banana_count = 0
    broccoli_count = 0
    plate_count = 0
    height, width = red.shape
    for i in range (0, height):
        for j in range (0, width):
            red_rgb_value = red[i, j]
            green_rgb_value = green[i, j]
            blue_rgb_value = blue[i, j]
# Call the function `classify_pixel` using the pixel's red, green, and blue RGB values.
# Add 1 to the count for the category returned by `classify_pixel`.
            if classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Red', 'Orange'):
                apple_count += 1
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Yellow'):
                banana_count += 1
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Green'):
                broccoli_count += 1
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Brown', 'Pink'):
                steak_count += 1
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('White'):
                rice_count += 1
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Gray'):
                plate_count += 1
            else:
                plate_count += 1
# Continue until every pixel in the image has been classified.
# Return the counts for each category in a dictionary.
    return {'Steak': steak_count, 'Rice': rice_count, 'Apple': apple_count, 'Banana': banana_count, 'Broccoli': broccoli_count, 'Plate/Background': plate_count}

# Helper function.
def covert_img(red, green, blue):
    '''This helper function takes a pixel's color and converts it into its category main color, and returns an image.'''
# Iterate through each pixel.
    for i in range (0, height):
        for j in range (0, width):
            red_rgb_value = red[i, j]
            green_rgb_value = green[i, j]
            blue_rgb_value = blue[i, j]
# Convert the pixel's color to the category's, returned by `classify_pixel`, main color.
            if classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Red', 'Orange'):
                RGB_data[i, j] = [255, 0, 0]
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Yellow'):
                RGB_data[i, j] = [255, 255, 0]
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Green'):
                RGB_data[i, j] = [0, 255, 0]
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Brown', 'Pink'):
                RGB_data[i, j] = [194, 126, 121]
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('White'):
                RGB_data[i, j] = [255, 255, 255]
            elif classify_pixel(red_rgb_value, green_rgb_value, blue_rgb_value) in ('Gray'):
                RGB_data[i, j] = [128, 128, 128]
            else:
                RGB_data[i, j] = [0, 0, 0]
# Return an image created by the array.    
    return Image.fromarray(RGB_data)

def main():
    '''
    Runs the main program by opening the sample image.
    Then it extracts the RGB color channels, identifies the food categories,
    calculates the percentage of the image covered by each category,
    and displays the original and modified images.
    '''
# Open the image and convert it into a RGB image.
    img = Image.open("C:\\Users\\hanse\\Downloads\\SteakDinner.jpeg").convert('RGB')
# Make the width and the height into global variables.
    global width, height 
# Find the width and the height of the image.
    width, height = img.size
# Make the image array into a global variable.
    global RGB_data
# Create an array from the image.
    RGB_data = np.array(img)
# Calculate the total number of pixels in the image.
    pixel_total = width * height
# Get the red, green, and blue color channels from the plate image.
# Go through every pixel in the entire image.
    for i in range (0, height):
        for j in range (0, width):
# For each pixel, determines its red, green, and blue RGB color channel values.
            red_RGB = RGB_data[:, :, 0]
            green_RGB = RGB_data[:, :, 1]
            blue_RGB = RGB_data[:, :, 2]
# Call the function `identify_foods` using the color channels.
    food_categories = identify_foods(red_RGB, green_RGB, blue_RGB)
# For each food, if the pixel count is greater than 0, divide its pixel count by the total number of pixels in the image and multiply by 100.
    for word in food_categories:
        if food_categories[word] > 0:
            food_coverage = ((food_categories[word])/pixel_total) * 100
# Display each food that was found and the percentage of the image it covers.
            print(f'{word} covers {food_coverage:.2f}% of the image.')
# Display the orginal image.    
    img.show()
# Display the modified image.    
    covert_img(red_RGB, green_RGB, blue_RGB).show()

if __name__ == "__main__":
    main()