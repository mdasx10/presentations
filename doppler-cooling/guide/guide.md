# doppler cooling: how light makes atoms cold: speaking guide

11 slides · 45 steps · planned 17:48

## Light can push

### 1. Colder means slower (1.5 min, from 0:00)

**step 0** · [open the talk here](../index.html#s1-0)

![Colder means slower, step 0](img/s01-0.jpg)

temperature is just how fast atoms jiggle. Room-temperature sodium: about 330 m/s along any direction, roughly the speed of sound.

> **understand it:** the ruler uses the one-direction rms speed σ = √(k_B T / m) for sodium (m = 23 u), so T ∝ σ². 300 K ↔ 329 m/s; 1 mK ↔ 0.60 m/s; 1 μK ↔ 1.9 cm/s.

**step 1** · [open the talk here](../index.html#s1-1)

![Colder means slower, step 1](img/s01-1.jpg)

laser cooling gets the same atoms down to about 30 cm/s: a thousand times slower, slower than you walk. A quarter of a millikelvin. _(pause)_ And it does it with light, which normally heats things up. _(ask your sunburn)_

→ so let's start with the smallest possible experiment: one atom, one photon.

### 2. One atom, one photon (2 min, from 1:30)

**step 0** · [open the talk here](../index.html#s2-0)

![One atom, one photon, step 0](img/s02-0.jpg)

this is velocity space. The dot is one sodium atom's velocity: 2 m/s to the right, straight into a laser coming from the right.

> **understand it:** velocity space keeps every kick the same size on screen. The plot shows the x and y parts of velocity; z is left out.

**step 1** · [open the talk here](../index.html#s2-1)

![One atom, one photon, step 1](img/s02-1.jpg)

it absorbs one photon. The photon's momentum ħk slows it by 2.9 cm/s. _(point at the readout: 2.000 → 1.971)_

> **understand it:** v_r = h/(mλ) = 6.626e-34 / (3.82e-26 kg × 589 nm) = 2.95 cm/s.

**step 2** · [open the talk here](../index.html#s2-2)

![One atom, one photon, step 2](img/s02-2.jpg)

a few nanoseconds later it spits the photon back out, in a random direction. Same size kick, random way. _(ask the room)_ What happens after thousands of these?

> **understand it:** the excited-state lifetime is 1/Γ = 16 ns. Spontaneous emission is (close to) isotropic, so its kicks average to zero but add up in a random walk.

**step 3** · [open the talk here](../index.html#s2-3)

![One atom, one photon, step 3](img/s02-3.jpg)

absorptions all point the same way, so they add up. Emissions point everywhere, so they mostly cancel. 68 photons: stopped. Notice the wobble, though. _(point at the trail)_ Remember it.

> **understand it:** a room-temperature atom (329 m/s) would need ~11,000 photons; at the maximum 30 million photons a second, under half a millisecond. 2 m/s ÷ 2.95 cm/s = 68. After N emissions the spread is about √(N/3) × 2.95 cm/s per axis: 14 cm/s here.

**step 4** · [open the talk here](../index.html#s2-4)

![One atom, one photon, step 4](img/s02-4.jpg)

but the beam doesn't know the atom stopped. It keeps pushing. _(pause)_

→ we need a push that knows which way the atom is going. That's where Doppler comes in.

### 3. Resonance, Doppler, two beams (2.5 min, from 3:30)

**step 0** · [open the talk here](../index.html#s3-0)

![Resonance, Doppler, two beams, step 0](img/s03-0.jpg)

an atom only absorbs light very close to one exact color. This curve is how many photons per second it scatters versus the laser's frequency. Laser on resonance: maximum. _(point at the peak)_

> **understand it:** the low-intensity scattering rate is (Γ/2)·s/(1 + (2Δ/Γ)²), a Lorentzian with full width Γ/2π = 9.79 MHz for the Na D2 line. 509 THz is the line's frequency (589 nm).

**step 1** · [open the talk here](../index.html#s3-1)

![Resonance, Doppler, two beams, step 1](img/s03-1.jpg)

now let the atom move. Running into the beam, it sees the light Doppler-shifted bluer. Running away, redder. _(let the sweep run, then drag)_ Same thing as a siren, just with light.

> **understand it:** shift = v/λ = 1.70 MHz per m/s at 589 nm. Half the line width is 4.9 MHz ↔ 2.9 m/s.

**step 2** · [open the talk here](../index.html#s3-2)

![Resonance, Doppler, two beams, step 2](img/s03-2.jpg)

here's the trick: tune the laser a little red, half a line width below. An atom at rest is now off-resonance. An atom running into the beam gets Doppler-shifted back into tune and gets pushed hard. _(ask the room)_ What about one running away?

> **understand it:** detuning δ = −Γ/2 = −2π × 4.9 MHz is the value that gives the lowest temperature, which we'll derive later.

**step 3** · [open the talk here](../index.html#s3-3)

![Resonance, Doppler, two beams, step 3](img/s03-3.jpg)

two beams, one from each side. Move right: the right beam looks bluer, closer to resonance, and wins. Move left: the left beam wins. Either way the push is against your motion. _(drag the atom both ways)_

→ let's plot that net push against velocity for every possible speed.

> **understand it:** each beam's push is ħk times its scattering rate, with Δ = δ ∓ kv for the two beams. We ignore interference between beams and saturation (low intensity).

### 4. Force against velocity (1.5 min, from 6:00)

**step 0** · [open the talk here](../index.html#s4-0)

![Force against velocity, step 0](img/s04-0.jpg)

horizontal: the atom's velocity. Vertical: the push it feels. Up is a push to the right.

**step 1** · [open the talk here](../index.html#s4-1)

![Force against velocity, step 1](img/s04-1.jpg)

the beam from the right pushes left, hardest for atoms moving right at 2.9 m/s, the ones Doppler-shifted exactly into tune.

**step 2** · [open the talk here](../index.html#s4-2)

![Force against velocity, step 2](img/s04-2.jpg)

the beam from the left: the mirror image.

**step 3** · [open the talk here](../index.html#s4-3)

![Force against velocity, step 3](img/s04-3.jpg)

add them. Moving right, pushed left; moving left, pushed right. _(point at the dot)_ That's our atom from the last slide.

**step 4** · [open the talk here](../index.html#s4-4)

![Force against velocity, step 4](img/s04-4.jpg)

zoom in near zero. It's a straight line through the origin. _(pause)_

> **understand it:** in units of one beam's maximum push, the slope at v = 0 is −0.35 per m/s for δ = −Γ/2. In general β = 4ħk² s (2|δ|/Γ) / (1 + (2δ/Γ)²)².

**step 5** · [open the talk here](../index.html#s4-5)

![Force against velocity, step 5](img/s04-5.jpg)

push proportional to minus velocity. That's friction, like a ball rolling through honey.

**step 6** · [open the talk here](../index.html#s4-6)

![Force against velocity, step 6](img/s04-6.jpg)

with beams on all six sides, it's friction in every direction. Steven Chu's group called it optical molasses.

→ friction should slow atoms down forever, right? Let's simulate a thousand of them.

## The floor

### 5. Simulated molasses (2 min, from 7:30)

**step 0** · [open the talk here](../index.html#s5-0)

![Simulated molasses, step 0](img/s05-0.jpg)

a simulation, not a cartoon: 1000 sodium atoms that are already slow, about 1 m/s, in six beams tuned half a line width red. Each dot is one atom's velocity, same axes as before. Lasers are off.

> **understand it:** tools/molasses_mc.js. Exact event-by-event Monte Carlo of the two-level, low-intensity model: each event is an absorption from one beam (rates from the Lorentzian with Δ = δ ∓ kv) and an isotropic emission. s = 0.1 per beam. No gravity, no positions, no interference between beams.

**step 1** · [open the talk here](../index.html#s5-1)

![Simulated molasses, step 1](img/s05-1.jpg)

lasers on. _(let it run)_ The whole cloud of velocities collapses toward zero, in about a tenth of a millisecond.

> **understand it:** the velocity damping time m/β is 32 μs here, so the temperature drops with a 16 μs time constant.

**step 2** · [open the talk here](../index.html#s5-2)

![Simulated molasses, step 2](img/s05-2.jpg)

and then it just... stops. About 240 microkelvin, and it won't go lower. _(ask the room)_ Why?

> **understand it:** the simulated mean over the last 160 μs is 238 μK; the theory says 235 μK (difference within sampling noise and the small velocity dependence the theory drops).

**step 3** · [open the talk here](../index.html#s5-3)

![Simulated molasses, step 3](img/s05-3.jpg)

zoom in on one atom. Every tiny step is a photon kick, like slide 2. The friction keeps pulling it in, the random kicks keep shoving it out. Remember the wobble? That's the floor.

→ so let's balance the two and see where the floor is.

> **understand it:** three microseconds of simulated time, about 25 scattered photons, 50 kicks. One kick is 2.9 cm/s, the cloud's rms speed per axis is 29 cm/s.

### 6. The Doppler limit (1.5 min, from 9:30)

**step 0** · [open the talk here](../index.html#s6-0)

![The Doppler limit, step 0](img/s06-0.jpg)

two things change the spread of velocities. Friction shrinks it, faster when the cloud is hot.

> **understand it:** from F = −βv, d⟨v²⟩/dt = 2⟨v·F⟩/m = −(2β/m)⟨v²⟩ (per axis).

**step 1** · [open the talk here](../index.html#s6-1)

![The Doppler limit, step 1](img/s06-1.jpg)

the kicks grow it at a steady rate, no matter how cold you are. Each photon: one kick in, one kick out. _(point at 2 v_r²)_

> **understand it:** a random walk: each kick of size v_r adds v_r² to ⟨v²⟩ on average. Per axis with two beams, absorption kicks lie along the axis; the isotropic emissions from all six beams contribute the same amount, so 1D bookkeeping holds: heating = 2 v_r² R with R the photon rate from that axis's pair.

**step 2** · [open the talk here](../index.html#s6-2)

![The Doppler limit, step 2](img/s06-2.jpg)

set cooling equal to heating. Both friction and photon rate are proportional to laser power, so power cancels. What's left depends only on the detuning. _(pause)_

> **understand it:** R = Γ s/(1 + x²) for the pair, β = 4ħk² s·x/(1 + x²)², v_r = ħk/m. Then m⟨v²⟩ = m v_r² R m/β = (ħΓ/4)(1 + x²)/x.

**step 3** · [open the talk here](../index.html#s6-3)

![The Doppler limit, step 3](img/s06-3.jpg)

minimize over the detuning: best at half a line width, and the floor is ħΓ/2. Only the line width of the atom survives. That's the Doppler limit.

**step 4** · [open the talk here](../index.html#s6-4)

![The Doppler limit, step 4](img/s06-4.jpg)

for sodium: 235 microkelvin. The simulation got 238. _(beat)_ Let's check the whole curve, not just one point.

→ what happens if you tune the laser differently?

> **understand it:** T_D = ħΓ/2k_B = (1.0546e-34 × 6.154e7)/(2 × 1.3806e-23) = 235.0 μK (Steck's sodium D-line data agrees).

### 7. Best detuning (1.5 min, from 11:00)

**step 0** · [open the talk here](../index.html#s7-0)

![Best detuning, step 0](img/s07-0.jpg)

the theory's floor against how far below resonance we tune. Too close: weak friction, lots of photons. Too far: almost no friction. Best in between. _(let the sweep run; it pauses at 4.9 MHz)_

> **understand it:** kB T = (ħΓ/4)(1 + x²)/x with x = 2|δ|/Γ; δ/2π = 4.9 MHz is x = 1.

**step 1** · [open the talk here](../index.html#s7-1)

![Best detuning, step 1](img/s07-1.jpg)

the dots are the same Monte Carlo as before, run at four detunings. They land on the curve.

> **understand it:** tools/detuning_scan.js: 2000 atoms each, |δ| = Γ/4, Γ/2, Γ, 2Γ → 301, 239, 293, 496 μK vs theory 294, 235, 294, 499 μK.

**step 2** · [open the talk here](../index.html#s7-2)

![Best detuning, step 2](img/s07-2.jpg)

and in 1985 Chu's group at Bell Labs measured about 240 microkelvin. Right on the limit. Textbooks are written. _(pause)_

→ then, in 1988, someone measured it again.

> **understand it:** Chu, Hollberg, Bjorkholm, Cable & Ashkin, PRL 55, 48 (1985): ~240 μK by time of flight, "approximately the quantum limit for this atomic transition."

## Below the floor

### 8. The probe above (2 min, from 12:30)

**step 0** · [open the talk here](../index.html#s8-0)

![The probe above, step 0](img/s08-0.jpg)

to measure the temperature you switch off the lasers, let the atoms fall through a probe beam, and time the pulse of light. Hotter clouds smear out more. For convenience they put the probe above the cloud: at 240 μK, plenty of atoms should fly up through it.

> **understand it:** Lett, Watts, Westbrook, Phillips, Gould & Metcalf, PRL 61, 169 (1988). The story of the probe is from NIST's own account (NIST SP 958). The height of the first probe in the animation is illustrative; the account doesn't give it.

**step 1** · [open the talk here](../index.html#s8-1)

![The probe above, step 1](img/s08-1.jpg)

release. _(let it play)_ Several days of this. No signal. _(pause for the laugh)_

> **understand it:** animation is a simulation at 43 μK (σ = 12.5 cm/s): atoms rise less than a millimetre on average. For a probe 8 mm up, ~9% of a 240 μK cloud would reach it, ~0.07% of a 43 μK cloud.

**step 2** · [open the talk here](../index.html#s8-2)

![The probe above, step 2](img/s08-2.jpg)

so they moved the probe 12 mm below the cloud. Strong signal, immediately. The atoms were so cold that gravity turned them around before they could reach the probe above.

**step 3** · [open the talk here](../index.html#s8-3)

![The probe above, step 3](img/s08-3.jpg)

here's what a probe below sees: a pulse. Its width is the spread of speeds.

> **understand it:** arrival time t = (v + √(v² + 2gh))/g with h = 12 mm; mean 49.5 ms, spread ≈ σ_v/g ≈ 13 ms at 43 μK. Cloud size and probe thickness ignored.

**step 4** · [open the talk here](../index.html#s8-4)

![The probe above, step 4](img/s08-4.jpg)

dashed is what the textbook limit, 240 μK, would give. The real pulse was much narrower: 43 microkelvin. They checked it three other ways. Same answer. _(pause)_

→ let's put that on the ruler.

> **understand it:** the NIST account says the Bell Labs high values were later traced to stray magnetic fields from an ion pump.

### 9. Below the floor (1 min, from 14:30)

**step 0** · [open the talk here](../index.html#s9-0)

![Below the floor, step 0](img/s09-0.jpg)

same ruler as the start. Warm line: the Doppler limit, 235 μK. Bell Labs 1985 sits right on it.

**step 1** · [open the talk here](../index.html#s9-1)

![Below the floor, step 1](img/s09-1.jpg)

and 1988 lands here. _(point)_ Below the floor.

**step 2** · [open the talk here](../index.html#s9-2)

![Below the floor, step 2](img/s09-2.jpg)

six times colder than a limit we derived. _(ask the room)_ Which assumption broke? _(let them guess: the physics of friction? the kicks? the atom?)_

→ the atom.

### 10. Sisyphus cooling (2 min, from 15:30)

**step 0** · [open the talk here](../index.html#s10-0)

![Sisyphus cooling, step 0](img/s10-0.jpg)

our whole derivation used a two-level atom: one ground level, one excited.

**step 1** · [open the talk here](../index.html#s10-1)

![Sisyphus cooling, step 1](img/s10-1.jpg)

real sodium's ground level is really several sublevels with different spin orientations.

> **understand it:** sodium's 3S ground state has F = 1 and F = 2, eight magnetic sublevels in all. Two stand in for them here.

**step 2** · [open the talk here](../index.html#s10-2)

![Sisyphus cooling, step 2](img/s10-2.jpg)

and in the molasses, the beams interfere, so the light's polarization changes every fraction of a wavelength. That shifts each sublevel's energy up and down, out of step with each other: hills and valleys.

> **understand it:** lin⊥lin configuration: the polarization cycles linear → circular → linear over λ/4, and the σ± light shifts of the two m-states alternate with period λ/2.

**step 3** · [open the talk here](../index.html#s10-3)

![Sisyphus cooling, step 3](img/s10-3.jpg)

an atom moving along climbs a hill, slowing down. Near the top it's most likely to absorb and get pumped into the other sublevel, which is at the bottom of its valley. The photon it emits carries off the difference. Uphill again. Every time. Like Sisyphus. _(watch it end up stuck)_

> **understand it:** schematic: energies in arbitrary units; drops at the hilltops idealize a pumping probability that peaks there. Dalibard & Cohen-Tannoudji, J. Opt. Soc. Am. B 6, 2023 (1989).

**step 4** · [open the talk here](../index.html#s10-4)

![Sisyphus cooling, step 4](img/s10-4.jpg)

Doppler cooling is real. Its floor was real for a two-level atom. Real atoms just had another trick.

**step 5** · [open the talk here](../index.html#s10-5)

![Sisyphus cooling, step 5](img/s10-5.jpg)

Sisyphus gets close to the next floor: the kick from a single photon, 2.4 μK for sodium. Remember the wobble from slide 2? That's what it becomes. The three people in this story shared the 1997 Nobel Prize.

> **understand it:** recoil temperature T_r = m v_r²/k_B = 2.40 μK (Steck's definition). NIST reports cesium sub-Doppler temperatures of about 1–2 μK, about 100× below its Doppler limit.

### 11. References (0.3 min, from 17:30)

**step 0** · [open the talk here](../index.html#s11-0)

![References, step 0](img/s11-0.jpg)
