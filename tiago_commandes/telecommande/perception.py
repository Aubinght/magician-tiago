def process_image(image_path):
    """
    Mock function to process an image and update the 3D model.
    In the future, this will run the deep learning reconstruction.
    """
    print(f"[Perception] Processing {image_path} for 3D reconstruction...")
    # TODO: Implement 3D reconstruction logic here
    
    # Fake result
    print(f"[Perception] Added features from {image_path} to global map.")
    return True

def save_model(output_path="scene_model.ply"):
    print(f"[Perception] Saving 3D model to {output_path}...")
