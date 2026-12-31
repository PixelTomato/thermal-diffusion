# thermal-diffusion
![A screenshot of the application. The background is gray with blobs of glowing orange and white heat. A debug menu in the top left shows temperature at the mouse in Kelvin along with profiling information.](demo.png)
A simulation of thermal propagation through steel. Click with the left mouse button to heat the region under the cursor to 3,310 K. Click with the right mouse button to instantly cool the targeted region to 0 K.

The heat transfer is visualized using an approximate temperature-based blackbody colormap for carbon steel.

This project is not intended to simulate real-world material properties and thermodynamics perfectly. Instead, it serves as an optimization experiment (direct pixel buffers and vectorization) and a visual aid for exploring the mechanics of heat transfer.

## Run Locally

1. Clone the project

```bash
git clone https://github.com/PixelTomato/thermal-diffusion.git
```

2. Select the project directory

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
