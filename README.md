# thermal-diffusion
![A screenshot of the application. The background is gray with blobs of glowing orange and white heat. A debug menu in the top left shows temperature at the mouse in Kelvin along with profiling information.](demo.png)
A simulation of thermal propogation through steel. Click with the left mouse button to target an area with a blowtorch, bringing it to roughly 3,310 K. Click with the right mouse button to instantly cool the targeted region to 0 K.

The heat transfer is visualized using a approximate temperature-based blackbody colormap for carbon steel.

This project is not intended to perfectly simulate real-world material properties and thermodynamics. Instead, it serves as a optimization experiment (direct pixel buffers and vectorization) as well as a visual aid for exploring the mechanics behind heat transfer.

## Run Locally

1. Clone the project

```bash
git clone https://github.com/PixelTomato/thermal-diffusion.git
```

2. Select project directory

```bash
cd thermal-diffusion
```

3. Install dependencies (consider a .venv)
```bash
pip install numpy pygame-ce
```

4. Run

```bash
python main.py
```

## Compatibility
This project uses fully cross-platform libraries to maximize portability. It has been tested to work on Windows 10. No macOS or Linux testing has been done at this time, though no specific issues are anticipated.
