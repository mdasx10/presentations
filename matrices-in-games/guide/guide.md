# Moving Pictures with Matrices: Linear Algebra in Video Games: speaking guide

10 slides · 31 steps · planned 5:00

## Introduction

### 1. Title (0.25 min, from 0:00)

**step 0** · [open the talk here](../index.html#s1-0)

![Title, step 0](img/s01-0.jpg)

My project is about video games, and the linear algebra that moves everything you see on the screen.

That ship on the left is a real game object, and by the end you'll see it's really just a matrix.

_(point at the ship; on the next advance it stays put while the title clears)_

→ so let's take that ship apart.

> **understand it:** Topic 6 of Linear Algebra in Everyday Life. The ship is drawn live from the same 8 vertices used on the next slide.

## Application

### 2. A ship is a matrix (0.5 min, from 0:15)

**step 0** · [open the talk here](../index.html#s2-0)

![A ship is a matrix, step 0](img/s02-0.jpg)

In a game, every character, car or spaceship is a mesh: a shape built out of triangles.

This ship is seven triangles.

_(point along a couple of the edges)_

> **understand it:** A polygon mesh is a set of vertices, edges and faces that defines a 3D object's shape; most game meshes use triangles because three points always lie in one flat plane (Wikipedia, "Polygon mesh"; Adobe, "3D Polygon Modeling").

**step 1** · [open the talk here](../index.html#s2-1)

![A ship is a matrix, step 1](img/s02-1.jpg)

The corners are called vertices. Each one is just a point with coordinates, like the nose at _(0, 3)_.

My ship has 8 so we can actually read them. A real 3D character has thousands, each with x, y and z.

> **understand it:** The triangles share corners, so 7 triangles need only 8 vertices. Games store each vertex once and list triangles as triples of vertex numbers.

**step 2** · [open the talk here](../index.html#s2-2)

![A ship is a matrix, step 2](img/s02-2.jpg)

Write each vertex as a column and you get one 2 by 8 matrix. That matrix is the ship.

Top row is the x's, bottom row is the y's. Move the ship, and you're really changing this matrix.

_(let the numbers land before you talk)_

→ so what does a game actually do to that matrix? Here's what I found.

> **understand it:** Column order follows the vertices nose, left and right shoulder, left and right wingtip, centre, left and right tail. In 3D the matrix would be 3 by n (or 4 by n with a row of 1s, for translation).

## Research

### 3. Model, view, projection (0.6 min, from 0:45)

**step 0** · [open the talk here](../index.html#s3-0)

![Model, view, projection, step 0](img/s03-0.jpg)

So what does a game actually do with those vertices? I found it's the same three steps in basically every engine.

Every object starts out in model space: its own little grid, with itself in the middle.

> **understand it:** Sources: Joey de Vries, LearnOpenGL, "Coordinate Systems"; Mozilla MDN, "WebGL model view projection". Real engines do this in 3D with 4×4 matrices; the figure is 2D so we can watch it.

**step 1** · [open the talk here](../index.html#s3-1)

![Model, view, projection, step 1](img/s03-1.jpg)

Multiply by the model matrix and the ship gets turned and placed into the level, with everything else.

That's world space.

_(point at the ship landing among the asteroids)_

> **understand it:** Unity stores this as a 4×4 matrix on every object, localToWorldMatrix. One matrix holds the object's scale, rotation and position.

**step 2** · [open the talk here](../index.html#s3-2)

![Model, view, projection, step 2](img/s03-2.jpg)

Then the view matrix moves the whole world so the camera sits in the middle, looking straight ahead.

The camera never really moves. The world moves around it.

_(pause on the frame)_

> **understand it:** The view matrix is the inverse of the camera's own placement: shifting the camera right is the same as shifting the world left.

**step 3** · [open the talk here](../index.html#s3-3)

![Model, view, projection, step 3](img/s03-3.jpg)

Last, the projection matrix flattens what the camera sees onto the screen, and it turns into pixels.

And the graphics card does this for every vertex, every frame, about 60 times a second.

→ so let's look at those multiplications up close, starting with a rotation.

> **understand it:** The GPU runs a small program, the vertex shader, once per vertex, thousands of them in parallel (Khronos OpenGL wiki, "Vertex Shader"). Games aim for 60 frames per second. The pixel grid here is a coarse 48 × 27; a real screen is 1920 × 1080. The asteroids and camera are made up for the figure.

## Connection

### 4. A matrix is a move (0.6 min, from 1:21)

**step 0** · [open the talk here](../index.html#s4-0)

![A matrix is a move, step 0](img/s04-0.jpg)

Here's the idea that connects games to linear algebra. Two arrows: î is one step right, ĵ is one step up.

The gold point v is _(2, 1)_, so it's just 2 of î plus 1 of ĵ. That recipe is all v is.

_(point at the dashed path: two green steps, one pink step)_

> **understand it:** Every point in the plane is some amount of î plus some amount of ĵ; those amounts are its coordinates.

**step 1** · [open the talk here](../index.html#s4-1)

![A matrix is a move, step 1](img/s04-1.jpg)

Quick question. If I turn the whole grid 90° to the left, where does v end up?

_(ask the room, wait a few seconds for a guess)_

**step 2** · [open the talk here](../index.html#s4-2)

![A matrix is a move, step 2](img/s04-2.jpg)

Watch. î lands on _(0, 1)_, ĵ lands on _(−1, 0)_, and v just rides along.

Those two landing spots are the columns of the matrix R. That's the whole trick: a matrix's columns tell you where î and ĵ go.

_(point at the green column, then the pink column)_

> **understand it:** This is how Grant Sanderson explains it in 3Blue1Brown's "Linear transformations and matrices" (Essence of Linear Algebra, ch. 3).

**step 3** · [open the talk here](../index.html#s4-3)

![A matrix is a move, step 3](img/s04-3.jpg)

And since v is still 2 of the new î plus 1 of the new ĵ, Rv is 2 times _(0, 1)_ plus 1 times _(−1, 0)_, which is _(−1, 2)_. Exactly where it landed.

Same thing works for any angle; that's the general rotation matrix. Games plug in the angle the player is facing.

_(drag on the grid to turn it to other angles; the matrix numbers follow)_

→ now let's do this to an actual ship.

> **understand it:** At θ = 90°, cos θ = 0 and sin θ = 1, which gives our R. Turning is linear, so the recipe 2î + 1ĵ survives the move: R(2î + ĵ) = 2Rî + Rĵ.

## Mathematical demonstration

### 5. Worked example (0.9 min, from 1:57)

**step 0** · [open the talk here](../index.html#s5-0)

![Worked example, step 0](img/s05-0.jpg)

Now my own example. Here's a ship with three corners, stored as the matrix P.

Top row is x, bottom row is y, and each column is one corner: A is the nose, B the left wing, C the right wing.

_(point at each gold corner, then its column)_

> **understand it:** Storing all the corners as columns of one matrix means one multiplication moves every corner at once.

**step 1** · [open the talk here](../index.html#s5-1)

![Worked example, step 1](img/s05-1.jpg)

The player presses left, so the ship turns 90°. That's R from the last slide. Operation one: matrix multiplication.

For the nose, row times column: 0 times 0 plus −1 times 2 is −2, and 1 times 0 plus 0 times 2 is 0. So A goes to _(−2, 0)_.

Do the same for B and C, put the answers side by side, and that's RP. The nose points left now.

_(point at the ghost, then the turned ship)_

**step 2** · [open the talk here](../index.html#s5-2)

![Worked example, step 2](img/s05-2.jpg)

Now it grabs a power-up that doubles its size. That's S, just 2 on the diagonal.

Instead of turning and then growing every corner, I multiply S times R first, and get one matrix M that does both.

M times P gives _(−4, 0)_, _(2, −2)_, _(2, 2)_, which is exactly 2 times RP. Same answer, one step. Real games do this.

> **understand it:** Matrix multiplication is associative, S(RP) = (SR)P, so the combined M is always the same as doing R then S.

**step 3** · [open the talk here](../index.html#s5-3)

![Worked example, step 3](img/s05-3.jpg)

Last, the ship flies to its spot in the world, _(5, 2)_. Operation two: matrix addition, add 5 to every x and 2 to every y.

T repeats the same column because every corner moves the same amount.

So the game draws the ship through _(1, 2)_, _(7, 0)_ and _(7, 4)_: facing left, twice as big, in the right place.

→ but how do we know that answer is right? let's check it.

> **understand it:** Translation isn't a 2×2 matrix multiplication (it moves the origin), which is why it's an addition here; games fold it in with 3×3 "homogeneous" matrices.

### 6. Order of moves (0.45 min, from 2:51)

**step 0** · [open the talk here](../index.html#s6-0)

![Order of moves, step 0](img/s06-0.jpg)

One more thing, and it's the classic bug in game programming: the order you do the moves in.

Same ship P, same turn R, 90° left, and the same move T, out to _(5, 2)_.

_(point at R, then T)_

**step 1** · [open the talk here](../index.html#s6-1)

![Order of moves, step 1](img/s06-1.jpg)

The right way: turn the ship where it is, then slide it out to _(5, 2)_. That's RP plus T.

Corners land on _(3, 2)_, _(6, 1)_ and _(6, 3)_: facing left, parked where we wanted.

_(trace the turn, then the slide)_

> **understand it:** RP = [−2 1 1; 0 −1 1], add 5 to each x and 2 to each y. P's centre is the origin, so R turns it in place.

**step 2** · [open the talk here](../index.html#s6-2)

![Order of moves, step 2](img/s06-2.jpg)

Now swap them. Slide out first, then turn.

But a rotation matrix always turns around the origin, so the ship swings round like it's on a string.

_(follow the dashed arc with your hand, then pause)_

It ends at _(−4, 5)_, _(−1, 4)_, _(−1, 6)_. Nowhere near where it should be.

> **understand it:** P + T = [5 4 6; 4 1 1], then R sends (x, y) to (−y, x).

**step 3** · [open the talk here](../index.html#s6-3)

![Order of moves, step 3](img/s06-3.jpg)

So R of _(P plus T)_ is not RP plus T. With matrices, order matters.

That's why games always turn a ship first, around its own centre, and move it last.

→ so how do I know my answers are right? There's a check.

> **understand it:** R(P + T) = RP + RT, so the gap between the two ships is RT − T: the move itself got turned, (5, 2) became (−2, 5). Game engines build the model matrix as T·R·S, which applies scale, then rotation, then translation (right to left).

## Checking the answer

### 7. Determinant check (0.6 min, from 3:18)

**step 0** · [open the talk here](../index.html#s7-0)

![Determinant check, step 0](img/s07-0.jpg)

How do I know my answer is right? I connected it to determinants.

For a 2×2 matrix it's ad minus bc, and it's the number the matrix multiplies every area by.

The gold square has area 1, and the ship has area 3: half of base 2 times height 3.

_(point at the square, then the ship)_

> **understand it:** |det A| is the area of the parallelogram the unit square lands on; every shape's area gets multiplied by the same number.

**step 1** · [open the talk here](../index.html#s7-1)

![Determinant check, step 1](img/s07-1.jpg)

The turn R has determinant 0 times 0 minus negative 1 times 1, which is 1. So turning shouldn't change any area.

And it doesn't: still 1 and 3.

**step 2** · [open the talk here](../index.html#s7-2)

![Determinant check, step 2](img/s07-2.jpg)

The turn-and-double matrix M from my demonstration has determinant 4, so every area should get 4 times bigger.

The square becomes 2 by 2, area 4. The ship: base 4, height 6, half of that is 12, which is 4 times 3. It checks out.

_(point at the 12, then the 4)_

> **understand it:** M's corners are (−4, 0), (2, −2), (2, 2): base from (2, −2) to (2, 2) is 4, height back to x = −4 is 6. Moving with T doesn't change size, so the final ship is 12 too. det(SR) = det S · det R = 4 · 1.

**step 3** · [open the talk here](../index.html#s7-3)

![Determinant check, step 3](img/s07-3.jpg)

Bonus: what does the sign mean? Stretch the ship sideways by k and the determinant is just k.

_(let the sweep play: it squashes flat, then comes back)_

At 0 the ship is squashed flat into a line: no area at all. Go negative and it comes back mirrored: wings B and C swap. That's how a game flips a sprite to face the other way.

_(drag left and right on the picture to replay it)_

→ so the maths checks out. But why do games bother with matrices at all? Speed.

> **understand it:** det 0 means the matrix has no inverse: the flat ship can't be un-squashed. A negative determinant reverses orientation (clockwise corners become anticlockwise).

## Efficiency

### 8. Why it is fast (0.65 min, from 3:54)

**step 0** · [open the talk here](../index.html#s8-0)

![Why it is fast, step 0](img/s08-0.jpg)

In my demo, moving was an addition, so it couldn't join the other matrices. Games fix that with one trick: add a 1 as a third coordinate.

Now this 3×3 matrix moves every point by _(5, 2)_, and it's a multiplication.

_(point at the gold 1, then at the ship sliding along the arrow)_

> **understand it:** these are homogeneous coordinates (Shreiner et al., OpenGL Programming Guide). The last column of the matrix holds the move; the 1 in the point picks it up: 1·x + 0·y + 5·1 = x + 5.

**step 1** · [open the talk here](../index.html#s8-1)

![Why it is fast, step 1](img/s08-1.jpg)

So turning, growing and moving all multiply into one matrix, G.

Check it on the nose, _(0, 2)_: G sends it to _(1, 2)_, same answer as my demo.

_(wait for the ship to land, point at the gold nose)_

> **understand it:** G = T·M with M = [[0, −2], [2, 0]] (turn 90°, double the size) padded to 3×3. Row one: 0·0 + (−2)·2 + 5·1 = 1. Row two: 2·0 + 0·2 + 2·1 = 2.

**step 2** · [open the talk here](../index.html#s8-2)

![Why it is fast, step 2](img/s08-2.jpg)

Why does that matter? Take a 3D character with 10,000 vertices.

In 3D the matrices are 4×4, so each one costs 16 multiplications per vertex. Three of them, one at a time, is 48: that's 480,000 multiplications for one frame.

_(drag on the ship to spin it if you like)_

> **understand it:** 10,000 vertices is an example size. The three matrices are model, view and projection; a 4×4 matrix times a 4-vector is 16 multiplications. 10,000 × 48 = 480,000.

**step 3** · [open the talk here](../index.html#s8-3)

![Why it is fast, step 3](img/s08-3.jpg)

Multiply the three matrices together first. That costs 128 multiplications once, then each vertex needs only 16.

About three times less work, every frame. That's why games combine matrices.

_(pause on the two bars)_

→ so, wrapping up.

> **understand it:** two 4×4 products are 2 × 64 = 128. 10,000 × 16 + 128 = 160,128. At 60 fps: 480,000 × 60 = 28.8 million and 160,128 × 60 ≈ 9.6 million a second.

## Conclusion and reflection

### 9. Conclusion (0.35 min, from 4:33)

**step 0** · [open the talk here](../index.html#s9-0)

![Conclusion, step 0](img/s09-0.jpg)

To wrap up: in a game, every object is a matrix of points, one column per corner.

Turning and resizing are matrix multiplication, moving is one more column, the determinant checks the size, and combining matrices first is what makes 60 frames a second possible.

_(drag on the ship to turn it: the matrix updates live)_

> **understand it:** the matrix holds the 8 corners of the ship from the start of the talk (nose, cockpit, wings, centre, tail), x in the top row and y in the bottom row.

**step 1** · [open the talk here](../index.html#s9-1)

![Conclusion, step 1](img/s09-1.jpg)

Most interesting for me: a matrix's columns are just where the two arrows land, so I can picture a rotation matrix instead of memorising it.

What surprised me was how much maths one frame takes: hundreds of thousands of multiplications, and graphics cards are built to do them all at once.

I used to see matrices as tables of numbers. Now I see them as moves you can stack together.

_(the ship turns a quarter turn while you talk: the matrix is the move)_

→ here are my sources.

> **understand it:** the same maths shows up in animated films, phone camera filters and AR, map apps that turn as you walk, and AI models, which are mostly huge matrix multiplications.

## Works cited

### 10. Works cited (0.1 min, from 4:54)

**step 0** · [open the talk here](../index.html#s10-0)

![Works cited, step 0](img/s10-0.jpg)

These are my sources. The worked example and the speed numbers are my own, built on them.

_(leave this up for questions)_

> **understand it:** MLA 9 format, alphabetical by author. Homogeneous coordinates and the model, view and projection matrices come from Shreiner et al. and LearnOpenGL; the 3Blue1Brown lesson is where the "columns are where î and ĵ land" picture comes from.
