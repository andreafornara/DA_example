import numpy as np
import pandas as pd
import xobjects as xo
import xtrack as xt

n_turns = 1_000_000
context = xo.ContextCupy(device=0)  # on CPU: xo.ContextCpu(omp_num_threads='auto')

# Load line
line = xt.load('hllhc_v19_7TeV_round15cm_xing250_FQ_arcs_beambeam.json')['b1']  # or 'b2'

# Create particles: polar grid in normalised amplitude [sigma] and angle [deg]
r, angle = np.meshgrid(np.arange(3, 10, 0.03125), np.arange(0, 90.5, 0.5), indexing='ij')
r, angle = r.ravel(), angle.ravel()
particles = line.build_particles(
    x_norm=r * np.cos(np.deg2rad(angle)), y_norm=r * np.sin(np.deg2rad(angle)),
    delta=2.28e-4, nemitt_x=2.5e-6, nemitt_y=2.5e-6)

# Track
line.optimize_for_tracking()
line.discard_tracker()
line.build_tracker(_context=context)
particles = particles.copy(_context=context)
line.track(particles, num_turns=n_turns, with_progress=1000)

# Save
out = particles.to_pandas().sort_values('particle_id')
pd.DataFrame({'r': r, 'angle': angle, 'lost': out.state.values <= 0,
              'turn': out.at_turn.values}).to_csv('da.csv', index=False)
