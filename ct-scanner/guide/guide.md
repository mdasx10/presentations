# A CT scanner never takes a picture: speaking guide

11 slides · 35 steps · planned 5:00

## The puzzle

### 1. Who's this? (0.3 min, from 0:00)

**step 0** · [open the talk here](../index.html#s1-0)

![Who's this?, step 0](img/s01-0.jpg)

quick one before I start: who's this? _(let the room guess; people see a face, an owl, a skull)_

**step 1** · [open the talk here](../index.html#s1-1)

![Who's this?, step 1](img/s01-1.jpg)

it's a slice straight across someone's back, seen from their feet. The white is bone, the round hole is where the spinal cord runs. My project is called "A CT scanner never takes a picture".

> **understand it:** a real scan from NEMA's public DICOM samples (GE scanner, 5 mm slice, 0.66 mm pixels), shrunk to 128 × 128 pixels. CT means computed tomography; "tomos" is Greek for slice.

**step 2** · [open the talk here](../index.html#s1-2)

![Who's this?, step 2](img/s01-2.jpg)

_(the ring appears and turns)_ it came out of a CT scanner, the ring you slide through at hospitals for a broken bone, a head injury or a check on your lungs. Here's the thing: there's no camera in there. Nobody ever photographs that slice.

→ so what does it actually measure?

> **understand it:** the ring (the gantry) holds an X-ray tube and an arc of detectors opposite it, spinning around the patient a couple of times a second; the drawing is a schematic. Godfrey Hounsfield built the first clinical scanner; the first patient was scanned in 1971 in London. He and Allan Cormack, who worked out the maths, shared the 1979 Nobel Prize in Physiology or Medicine.

### 2. One beam, one sum (0.45 min, from 0:18)

**step 0** · [open the talk here](../index.html#s2-0)

![One beam, one sum, step 0](img/s02-0.jpg)

here's a strip of the body, four little squares. Each number is how strongly that square absorbs X-rays: 1 for soft tissue, 3 for bone. The tube on the left fires a beam at a detector on the right.

**step 1** · [open the talk here](../index.html#s2-1)

![One beam, one sum, step 1](img/s02-1.jpg)

_(advance; the beam fades as it goes)_ every square soaks up some of it. The detector just measures how much got through. Take a log and the absorptions add up: the detector reads one number, the sum, 6.

> **understand it:** Beer–Lambert law. Intensity drops by a factor e^(−μ·length) in each square, so I = I₀·e^(−(μ₁+μ₂+μ₃+μ₄)) for unit-width squares, and −ln(I/I₀) is exactly the sum. Real μ for soft tissue is about 0.2 per cm; dense bone absorbs two to three times more.

**step 2** · [open the talk here](../index.html#s2-2)

![One beam, one sum, step 2](img/s02-2.jpg)

and the catch: move the bone to the front and the detector still reads 6. One beam tells you how much, never where.

→ so let's give it more beams, on the smallest patient possible.

## Solving it by hand

### 3. The 2×2 patient (0.5 min, from 0:45)

**step 0** · [open the talk here](../index.html#s3-0)

![The 2×2 patient, step 0](img/s03-0.jpg)

meet our patient: four pixels. We don't know what's in them, so call them a, b, c, d. That's a matrix already: the row and column say where the pixel is, the entry says how much it absorbs.

**step 1** · [open the talk here](../index.html#s3-1)

![The 2×2 patient, step 1](img/s03-1.jpg)

fire a beam along each row. Top row reads 2, bottom row reads 4.

**step 2** · [open the talk here](../index.html#s3-2)

![The 2×2 patient, step 2](img/s03-2.jpg)

and one down each column: 2 and 4. Four beams, four numbers.

→ let's write those as equations.

> **understand it:** these are made-up values chosen so the arithmetic stays small; the real values are 1, 1, 1 and 3. Every number on these slides is computed in tools/compute.py.

### 4. Ax = p (0.5 min, from 1:15)

**step 0** · [open the talk here](../index.html#s4-0)

![Ax = p, step 0](img/s04-0.jpg)

list the pixels as one column, x. Each beam becomes a row of this matrix: a 1 where the beam crosses that pixel, a 0 where it misses. The readings go in p. So the whole scan is A-zero times x equals p.

**step 1** · [open the talk here](../index.html#s4-1)

![Ax = p, step 1](img/s04-1.jpg)

matrix times vector, row by column. Row 1 picks out a and b, adds them, and that has to equal the first reading, 2. Same for every row.

> **understand it:** rows of A = beams, columns of A = pixels, entry = how far that beam travels through that pixel (1 or 0 here). x lists pixels in reading order a, b, c, d. This is operation one: matrix multiplication.

**step 2** · [open the talk here](../index.html#s4-2)

![Ax = p, step 2](img/s04-2.jpg)

four equations, four unknowns. So we can solve it, right? _(ask the room; most will say yes)_

→ here's why not.

### 5. Same readings, different patients (0.65 min, from 1:45)

**step 0** · [open the talk here](../index.html#s5-0)

![Same readings, different patients, step 0](img/s05-0.jpg)

here's a patient that fits those readings: rows 2 and 4, columns 2 and 4. Check it.

**step 1** · [open the talk here](../index.html#s5-1)

![Same readings, different patients, step 1](img/s05-1.jpg)

and here's a completely different one. Same four readings. The scanner can't tell them apart.

**step 2** · [open the talk here](../index.html#s5-2)

![Same readings, different patients, step 2](img/s05-2.jpg)

here's A-zero again, the matrix from the last slide. Its determinant is zero, so it has no inverse and there's no single answer.

> **understand it:** det = 0 means some pattern is invisible to the beams. Here it's (+1, −1, −1, +1): add it to any patient and every row and column sum stays the same. That's operation two: the determinant.

**step 3** · [open the talk here](../index.html#s5-3)

![Same readings, different patients, step 3](img/s05-3.jpg)

so the scanner turns. Swap the column-2 beam for a diagonal one. Watch the matrix: only its last row changes, to 1 0 0 1, because the diagonal crosses a and d. We call the new matrix A. The scanner measures 4 along the diagonal; the first candidate would give 2, the second 6. Neither of them is our patient.

**step 4** · [open the talk here](../index.html#s5-4)

![Same readings, different patients, step 4](img/s05-4.jpg)

and A's determinant is 2, not zero. Now exactly one patient fits.

→ let's find it.

> **understand it:** this is why a real scanner spins all the way round: beams from more angles rule out every invisible pattern. A is A-zero with its last row (column 2) replaced by (1, 0, 0, 1), the diagonal through a and d. A real diagonal path is √2 longer per pixel; the scanner knows the geometry and divides it out.

### 6. Solving by elimination (0.65 min, from 2:24)

**step 0** · [open the talk here](../index.html#s6-0)

![Solving by elimination, step 0](img/s06-0.jpg)

the four beams as equations: top row, bottom row, first column, diagonal.

**step 1** · [open the talk here](../index.html#s6-1)

![Solving by elimination, step 1](img/s06-1.jpg)

write b, c and d in terms of a.

**step 2** · [open the talk here](../index.html#s6-2)

![Solving by elimination, step 2](img/s06-2.jpg)

then drop c and d into the one equation we haven't used yet, c plus d equals 4.

**step 3** · [open the talk here](../index.html#s6-3)

![Solving by elimination, step 3](img/s06-3.jpg)

tidy up: 6 minus 2a equals 4, so a is 1.

**step 4** · [open the talk here](../index.html#s6-4)

![Solving by elimination, step 4](img/s06-4.jpg)

put a = 1 back: b is 1, c is 1, d is 3.

**step 5** · [open the talk here](../index.html#s6-5)

![Solving by elimination, step 5](img/s06-5.jpg)

and there's our patient. Three pixels of soft tissue and one that absorbs three times as much: bone. That's the image, computed, never photographed.

→ there's a faster way to write those same steps.

> **understand it:** elimination by substitution. Check by plugging back in: a+b = 2, c+d = 4, a+c = 2, a+d = 4. All four readings match.

### 7. x = A⁻¹p (0.4 min, from 3:03)

**step 0** · [open the talk here](../index.html#s7-0)

![x = A⁻¹p, step 0](img/s07-0.jpg)

those steps can be packed into one matrix, the inverse of A. Multiply it by the readings and out come the pixels.

**step 1** · [open the talk here](../index.html#s7-1)

![x = A⁻¹p, step 1](img/s07-1.jpg)

first row times p: half of _(0 − 4 + 2 + 4)_, which is 1. That's a.

**step 2** · [open the talk here](../index.html#s7-2)

![x = A⁻¹p, step 2](img/s07-2.jpg)

all four rows: 1, 1, 1, 3. Same answer as by hand. And the nice part: A-inverse only depends on the beams, so the scanner can work it out once and use it on every patient.

→ so what happens with a real scan?

> **understand it:** I found A⁻¹ by solving a+b = p₁, c+d = p₂, a+c = p₃, a+d = p₄ for general readings: a = (p₃+p₄−p₂)/2, b = (2p₁+p₂−p₃−p₄)/2, c = (p₂+p₃−p₄)/2, d = (p₂−p₃+p₄)/2. Those coefficients are its rows. Operation three: the inverse. Check: A·x gives back (2, 4, 2, 4).

## A real scanner

### 8. A real scan (0.7 min, from 3:27)

**step 0** · [open the talk here](../index.html#s8-0)

![A real scan, step 0](img/s08-0.jpg)

back to our slice. A real scanner does exactly this, just bigger: thin beams straight through the body.

**step 1** · [open the talk here](../index.html#s8-1)

![A real scan, step 1](img/s08-1.jpg)

_(let it turn)_ every angle, every beam, one sum. This stripy picture is all the scanner ever records: one column per angle. Over thirty-two thousand numbers.

> **understand it:** computed by me from the real slice with scikit-image's radon transform: 180 angles, one degree apart, 182 parallel beams each. It's called a sinogram because each point in the body traces a sine wave. Real scanners use fan beams and many more, but it's the same kind of measurement.

**step 2** · [open the talk here](../index.html#s8-2)

![A real scan, step 2](img/s08-2.jpg)

now solve A x = p, with only four angles. Blurry: just like our twins, lots of patients fit four angles.

**step 3** · [open the talk here](../index.html#s8-3)

![A real scan, step 3](img/s08-3.jpg)

with all 180 angles, there's our face back. Sixteen thousand unknowns, thirty-two thousand equations: same idea as our 2 by 2, just way bigger.

→ but that system isn't square. How do you solve it?

> **understand it:** A here is 32,760 × 16,384 and almost all zeros (each beam crosses about 128 of the 16,384 pixels), so nobody computes its inverse. It's solved iteratively: guess, compare the guess's sums with the measured ones, correct, repeat. I used SART (scikit-image's iradon_sart), a version of the algebraic reconstruction technique from 1970; 3 rounds give a mean error of 1.6%. Many scanners use a related fast formula, filtered back projection, and modern ones increasingly go back to iterative solving because it allows lower doses.

### 9. A tall matrix (0.45 min, from 4:09)

**step 0** · [open the talk here](../index.html#s9-0)

![A tall matrix, step 0](img/s09-0.jpg)

one catch. A real scan gives more equations than unknowns: 32,760 readings for 16,384 pixels. So A is tall, not square, and a tall matrix has no determinant and no inverse.

> **understand it:** with perfect readings the extra equations all agree; real detectors are noisy, so they disagree slightly and no x fits every one exactly. Small version: add the other diagonal beam to the 2×2 and you get 6 equations for 4 pixels.

**step 1** · [open the talk here](../index.html#s9-1)

![A tall matrix, step 1](img/s09-1.jpg)

the fix: multiply both sides by the transpose of A. A-transpose-A is square, 16,384 by 16,384, so we're back to a square system, and its answer is the best fit: the picture whose sums come closest to all the readings. That's called least squares.

> **understand it:** the transpose swaps rows and columns, so Aᵀ is 16,384 × 32,760 and AᵀA is 16,384 × 16,384. Its solution minimises the total squared miss, Σ(Ax − p)². In the 6-beam 2×2, AᵀA has 3 on the diagonal and 1 everywhere else (every pixel is crossed by 3 beams, every pair shares 1), det(AᵀA) = 48, and solving gives 1, 1, 1, 3 again.

**step 2** · [open the talk here](../index.html#s9-2)

![A tall matrix, step 2](img/s09-2.jpg)

even that is far too big to eliminate by hand, or even to store, so the computer guesses. Start blank, work out what the guess's beam sums would be, compare with the real readings, nudge every pixel to shrink the difference, and go again. One round gets within a few percent; three rounds, under two.

→ so what did I learn?

> **understand it:** this is SART, the simultaneous algebraic reconstruction technique (Andersen and Kak, 1984), a refinement of Kaczmarz's 1937 method for solving big linear systems one equation at a time. It heads towards the best fit without ever forming A⁻¹ or even AᵀA. The error is the mean difference from the original slice, computed in tools/compute.py.

### 10. Takeaway (0.3 min, from 4:36)

**step 0** · [open the talk here](../index.html#s10-0)

![Takeaway, step 0](img/s10-0.jpg)

so: every CT slice is the answer to A x equals p. The beams are the matrix, the readings are p, the picture is x.

Say _(reflection, put it in your own words)_: what surprised me most was that the machine never sees the picture: it's maths all the way. The 2×2 showed me why a determinant matters: zero meant two patients looked identical. Linear algebra would also help in anything that rebuilds something from indirect measurements: MRI, earthquake imaging of the inside of the Earth, even GPS.

→ thanks. Questions?

> **understand it:** if asked "why not just use more beams at the same angle?": parallel beams at one angle only add rows that hit the same invisible patterns; you need new angles. If asked about dose: more angles means more X-rays, which is why iterative methods that cope with fewer, noisier measurements matter.

### 11. References (0.1 min, from 4:54)

**step 0** · [open the talk here](../index.html#s11-0)

![References, step 0](img/s11-0.jpg)
