import os
import shutil
import subprocess
import cv2
import fitz  # PyMuPDF
import numpy as np
import yaml

# Try to import pyzbar for heavy-duty QR detection on scans
try:
  from pyzbar.pyzbar import decode as pyzbar_decode, ZBarSymbol

  HAS_PYZBAR = True
except ImportError:
  HAS_PYZBAR = False
  print(
      "[INFO] 'pyzbar' not found. Using enhanced OpenCV detection. (Install"
      " pyzbar for best results)."
  )


def find_qr_centers(image):
  """Finds all QR codes in the full image and returns a list of normalized

  (center_x, center_y) coordinates ranging from 0.0 to 1.0.
  """
  height, width = image.shape[:2]
  centers = []

  # Add a white border in case the QR code is printed right against the edge of the page
  pad = 40
  padded_img = cv2.copyMakeBorder(
      image, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=[255, 255, 255]
  )
  gray = cv2.cvtColor(padded_img, cv2.COLOR_BGR2GRAY)

  # Try multiple image versions (raw grayscale + high-contrast thresholded for faded scans)
  _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
  images_to_try = [gray, binary]

  # Method 1: pyzbar (most reliable for scanned documents)
  if HAS_PYZBAR:
    for img_variant in images_to_try:
      decoded_objs = pyzbar_decode(img_variant, symbols=[ZBarSymbol.QRCODE])
      for obj in decoded_objs:
        x, y, w, h = obj.rect
        cx = (x - pad + w / 2.0) / width
        cy = (y - pad + h / 2.0) / height
        centers.append((cx, cy))
      if centers:
        return centers

  # Method 2: Enhanced OpenCV fallback
  detector = cv2.QRCodeDetector()
  for img_variant in images_to_try:
    retval, decoded_info, points, _ = detector.detectAndDecodeMulti(img_variant)
    if retval and points is not None:
      for pts in points:
        cx = (np.mean(pts[:, 0]) - pad) / width
        cy = (np.mean(pts[:, 1]) - pad) / height
        centers.append((cx, cy))
      if centers:
        return centers

  return centers


def is_in_top_right(centers, x_min=0.5, y_max=0.5):
  """Checks if any detected QR center is in the top-right quadrant:

  x > 0.5 (right half of page) and y < 0.5 (top half of page).
  """
  for cx, cy in centers:
    if cx >= x_min and cy <= y_max:
      return True
  return False


def is_in_bottom_left(centers, x_max=0.5, y_min=0.5):
  """If a page is rotated 180 degrees, a top-right QR code will appear in the bottom-left:

  x < 0.5 (left half of page) and y > 0.5 (bottom half of page).
  """
  for cx, cy in centers:
    if cx <= x_max and cy >= y_min:
      return True
  return False


def pdf_page_to_image(pdf_path, page_num=0, dpi=300):
  """Renders a PDF page at 300 DPI for crisp QR detection."""
  doc = fitz.open(pdf_path)
  page = doc.load_page(page_num)
  pix = page.get_pixmap(dpi=dpi)
  doc.close()

  img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
      pix.height, pix.width, pix.n
  )
  if pix.n == 4:
    img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
  elif pix.n == 3:
    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
  elif pix.n == 1:
    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
  return img


def process_directory(input_dir, output_dir):
  os.makedirs(output_dir, exist_ok=True)
  files = [f for f in sorted(os.listdir(input_dir)) if f.lower().endswith(".pdf")]

  if not files:
    print(f"[WARNING] No PDF files found in '{ os.path.abspath(input_dir) }'")
    return

  for filename in files:
    input_path = os.path.join(input_dir, filename)
    output_path = os.path.join(output_dir, f"Output_{filename}")

    try:
      img = pdf_page_to_image(input_path, page_num=0, dpi=300)

      # Detect QR codes on the upright image
      centers_0 = find_qr_centers(img)

      # 1. Check if QR is already in the top-right (X >= 50%, Y <= 50%)
      if is_in_top_right(centers_0, x_min=0.50, y_max=0.50):
        print(
            f"[OK]     {filename}: QR found in top-right"
            f" {[ (round(x,2), round(y,2)) for x,y in centers_0 ]}. Keeping"
            " same."
        )
        shutil.copy2(input_path, output_path)
        continue

      # 2. Check if QR is in the bottom-left (meaning rotating 180° puts it in top-right)
      #    OR explicitly rotate the image 180° and re-run detection in case upside-down QR failed to decode
      img_180 = cv2.rotate(img, cv2.ROTATE_180)
      centers_180 = find_qr_centers(img_180)

      if is_in_bottom_left(centers_0, x_max=0.50, y_min=0.50) or is_in_top_right(
          centers_180, x_min=0.50, y_max=0.50
      ):
        print(
            f"[ROTATE] {filename}: QR found at 180°"
            f" {[ (round(x,2), round(y,2)) for x,y in centers_180 ]}. Rotating"
            " PDF..."
        )
        subprocess.run(
            ["qpdf", input_path, output_path, "--rotate=+180"], check=True
        )
      else:
        print(
            f"[MISS]   {filename}: No QR detected in top-right (0° centers:"
            f" {centers_0}, 180° centers: {centers_180}). Keeping same."
        )
        shutil.copy2(input_path, output_path)

    except Exception as e:
      print(f"[ERROR]  {filename}: {e}")


if __name__ == "__main__":
  with open("config.yaml", "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

  process_directory(config["rotation_input_dir"], config["rotation_output_dir"])
