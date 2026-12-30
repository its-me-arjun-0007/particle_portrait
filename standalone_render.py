"""
Standalone Particle Portrait Renderer
Runs standalone local window render or outputs video/GIF files directly from CLI.
"""

import sys
import os
import argparse
import cv2
import numpy as np
from PIL import Image
from particle_engine import ParticlePortraitEngine


def main():
    parser = argparse.ArgumentParser(description="Standalone Particle Portrait Generator")
    parser.add_argument("--image", type=str, required=True, help="Path to input photo image")
    parser.add_argument("--output", type=str, default="particle_portrait.gif", help="Path to output GIF or MP4 file")
    parser.add_argument("--particles", type=int, default=8000, help="Number of particles (default: 8000)")
    parser.add_argument("--frames", type=int, default=120, help="Total animation frames (default: 120)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--message", type=str, default="Forever & Always", help="Personalized text overlay")
    parser.add_argument("--show", action="store_true", help="Display realtime render window")

    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"Error: Input image file '{args.image}' not found.")
        sys.exit(1)

    print(f"Loading image: {args.image}")
    engine = ParticlePortraitEngine(target_width=800, target_height=1000, num_particles=args.particles)

    print("Extracting feature points and color maps...")
    processed_data = engine.process_image(args.image)

    print(f"Generating {args.frames} frames with {args.particles} particles...")
    frames = engine.generate_animation_frames(processed_data, total_frames=args.frames, message=args.message)

    if args.show:
        print("Playing animation (press 'q' or Esc to exit)...")
        cv2.namedWindow("Particle Portrait", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Particle Portrait", 600, 750)

        while True:
            for frame in frames:
                # Convert RGB to BGR for OpenCV display
                bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                cv2.imshow("Particle Portrait", bgr_frame)
                key = cv2.waitKey(int(1000 / args.fps)) & 0xFF
                if key == 27 or key == ord('q'):
                    cv2.destroyAllWindows()
                    sys.exit(0)

    # Save to GIF / Video file
    output_path = args.output
    print(f"Saving output to: {output_path}")

    if output_path.endswith(".gif"):
        pil_frames = [Image.fromarray(f) for f in frames]
        pil_frames[0].save(
            output_path,
            save_all=True,
            append_images=pil_frames[1:],
            duration=int(1000 / args.fps),
            loop=0
        )
        print("GIF creation complete!")
    elif output_path.endswith((".mp4", ".avi")):
        h, w, _ = frames[0].shape
        fourcc = cv2.VideoWriter_fourcc(*'mp4v') if output_path.endswith('.mp4') else cv2.VideoWriter_fourcc(*'XVID')
        out_video = cv2.VideoWriter(output_path, fourcc, args.fps, (w, h))
        for f in frames:
            out_video.write(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        out_video.release()
        print("Video creation complete!")
    else:
        print("Unknown file extension. Supported formats: .gif, .mp4, .avi")

if __name__ == "__main__":
    main()
