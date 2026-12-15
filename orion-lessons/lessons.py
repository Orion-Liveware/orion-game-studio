"""Orion Game Studio lessons: three original games for ages 8-10, in English and Spanish.

Each step has a short instruction for the card (en, es) and, where blocks are added, the
whole script for the sprite as it should look after the step, in scratchblocks text with
English names. `// new` marks the lines added in that step. Names are swapped for the
Spanish ones (NAMES) before the blocks are translated.
"""

NEW = {'en': 'new!', 'es': '¡nuevo!'}

# Names that appear inside blocks, per lesson: English -> Spanish.
NAMES = {
    'star-catcher': {'Basket': 'Cesta', 'Star': 'Estrella', 'score': 'puntos'},
    'maze-escape': {'Robi': 'Robi', 'Portal': 'Portal', 'Guard': 'Guardia'},
    'sky-jumper': {'Jumper': 'Saltarín', 'Rock': 'Roca', 'y speed': 'velocidad y', 'score': 'puntos',
                   'Sky': 'Cielo', 'Game Over': 'Fin'},
}

LESSONS = [
    {
        'id': 'star-catcher',
        'urlId': 'stars',
        'name': {'en': 'Lesson 1: Star Catcher', 'es': 'Lección 1: Atrapa Estrellas'},
        'steps': [
            {'title': {
                'en': 'Stars are falling from the sky! Build a game where you catch them in a basket. Press the arrow to start.',
                'es': '¡Caen estrellas del cielo! Haz un juego para atraparlas con una cesta. Pulsa la flecha para empezar.'},
             'image': 'thumb'},
            {'title': {
                'en': 'Click the Basket sprite under the stage. Drag in these blocks so the basket follows your mouse.',
                'es': 'Haz clic en el objeto Cesta, debajo del escenario. Arrastra estos bloques para que la cesta siga al ratón.'},
             'sprite': 'Basket',
             'code': '''when flag clicked // new
go to x: (0) y: (-140) // new
forever // new
  set x to (mouse x) // new
end'''},
            {'title': {
                'en': 'Try it! Click the green flag and move your mouse left and right. Click the red stop sign when you are done.',
                'es': '¡Pruébalo! Haz clic en la bandera verde y mueve el ratón a los lados. Haz clic en la señal roja de parar al terminar.'},
             'image': 'flag'},
            {'title': {
                'en': 'Now click the Star sprite. Make it start at a random spot at the top of the sky.',
                'es': 'Ahora haz clic en el objeto Estrella. Haz que empiece en un lugar al azar arriba del cielo.'},
             'sprite': 'Star',
             'code': '''when flag clicked // new
go to x: (pick random (-220) to (220)) y: (180) // new'''},
            {'title': {
                'en': 'Make the star fall. When it reaches the bottom, send it back to the top.',
                'es': 'Haz que la estrella caiga. Cuando llegue abajo, mándala otra vez arriba.'},
             'sprite': 'Star',
             'code': '''when flag clicked
go to x: (pick random (-220) to (220)) y: (180)
forever // new
  change y by (-4) // new
  if <(y position) < (-170)> then // new
    go to x: (pick random (-220) to (220)) y: (180) // new
  end
end'''},
            {'title': {
                'en': 'Make a score. Click Variables, then Make a Variable. Type score and click OK.',
                'es': 'Crea un marcador. Haz clic en Variables y luego en Crear una variable. Escribe puntos y haz clic en Aceptar.'},
             'code': '''(score)'''},
            {'title': {
                'en': 'Still on the Star: add this at the bottom of forever. When the basket catches the star, you get a point.',
                'es': 'Sigue en la Estrella: agrega esto al final de por siempre. Si la cesta atrapa la estrella, ganas un punto.'},
             'sprite': 'Star',
             'code': '''forever
  ...
  if <touching (Basket v)?> then // new
    change [score v] by (1)
    start sound (Pop v)
    go to x: (pick random (-220) to (220)) y: (180)
  end
end'''},
            {'title': {
                'en': 'Click the Stage on the right. Start the score at 0 and end the game after 30 seconds.',
                'es': 'Haz clic en el Escenario, a la derecha. Empieza los puntos en 0 y termina el juego a los 30 segundos.'},
             'sprite': 'Stage',
             'code': '''when flag clicked // new
set [score v] to (0) // new
reset timer // new
wait until <(timer) > (30)> // new
stop [all v] // new'''},
            {'title': {
                'en': 'Play your game! How many stars can you catch in 30 seconds?',
                'es': '¡Juega! ¿Cuántas estrellas puedes atrapar en 30 segundos?'},
             'image': 'flag'},
            {'title': {
                'en': 'Make it harder: on the Star, change -4 so the star falls faster as your score goes up.',
                'es': 'Hazlo más difícil: en la Estrella, cambia -4 para que caiga más rápido cuando subes de puntos.'},
             'sprite': 'Star',
             'code': '''forever
  change y by ((-4) - ((score) / (5))) // new
end'''},
            {'title': {
                'en': 'Make it yours! Ideas: duplicate the Star to make more stars, add a rock that takes away points, or paint your own basket.',
                'es': '¡Hazlo tuyo! Ideas: duplica la Estrella para tener más, agrega una roca que quite puntos o pinta tu propia cesta.'},
             'image': 'thumb'},
        ],
    },
    {
        'id': 'maze-escape',
        'urlId': 'maze',
        'name': {'en': 'Lesson 2: Maze Escape', 'es': 'Lección 2: Escape del Laberinto'},
        'steps': [
            {'title': {
                'en': 'Robi the robot is lost in a maze! Use the arrow keys to guide Robi to the glowing portal.',
                'es': '¡Robi el robot se perdió en un laberinto! Usa las flechas del teclado para llevar a Robi al portal brillante.'},
             'image': 'thumb'},
            {'title': {
                'en': 'Click the Robi sprite. Make Robi start at the top left of the maze and say hello.',
                'es': 'Haz clic en el objeto Robi. Haz que Robi empiece arriba a la izquierda del laberinto y salude.'},
             'sprite': 'Robi',
             'code': '''when flag clicked // new
go to x: (START_X) y: (START_Y) // new
say [Help me find the portal!] for (2) seconds // new'''},
            {'title': {
                'en': 'Make the right arrow key move Robi. Put the if block inside forever.',
                'es': 'Haz que la flecha derecha mueva a Robi. Pon el bloque si dentro de por siempre.'},
             'sprite': 'Robi',
             'code': '''when flag clicked
go to x: (START_X) y: (START_Y)
say [Help me find the portal!] for (2) seconds
forever // new
  if <key (right arrow v) pressed?> then // new
    change x by (3) // new
  end
end'''},
            {'title': {
                'en': 'Stop Robi from walking through walls. Click the color in the touching block, then the eyedropper, then click a wall.',
                'es': 'Que Robi no atraviese paredes. Haz clic en el color del bloque tocando, luego en el gotero y luego en una pared.'},
             'sprite': 'Robi',
             'code': '''forever
  if <key (right arrow v) pressed?> then
    change x by (3)
    if <touching color [WALL]?> then // new
      change x by (-3) // new
    end
  end
end'''},
            {'title': {
                'en': 'Now the left arrow. Put this inside forever, under the first if. Tip: right-click a block and pick Duplicate.',
                'es': 'Ahora la flecha izquierda. Pon esto dentro de por siempre, debajo del primer si. Truco: haz clic derecho en un bloque y elige Duplicar.'},
             'sprite': 'Robi',
             'code': '''if <key (left arrow v) pressed?> then // new
  change x by (-3)
  if <touching color [WALL]?> then
    change x by (3)
  end
end'''},
            {'title': {
                'en': 'Now the up arrow. Put this inside forever too, under the last if.',
                'es': 'Ahora la flecha arriba. Pon esto también dentro de por siempre, debajo del último si.'},
             'sprite': 'Robi',
             'code': '''if <key (up arrow v) pressed?> then // new
  change y by (3)
  if <touching color [WALL]?> then
    change y by (-3)
  end
end'''},
            {'title': {
                'en': 'Now the down arrow. Put this inside forever too, under the last if.',
                'es': 'Ahora la flecha abajo. Pon esto también dentro de por siempre, debajo del último si.'},
             'sprite': 'Robi',
             'code': '''if <key (down arrow v) pressed?> then // new
  change y by (-3)
  if <touching color [WALL]?> then
    change y by (3)
  end
end'''},
            {'title': {
                'en': 'Try it! Click the green flag and drive Robi with the arrow keys. Robi should stop at every wall.',
                'es': '¡Pruébalo! Haz clic en la bandera verde y mueve a Robi con las flechas. Robi debe parar en cada pared.'},
             'image': 'flag'},
            {'title': {
                'en': 'Win the game! At the bottom of the forever loop, add a check for the portal.',
                'es': '¡Gana el juego! Al final del bucle por siempre, agrega una revisión del portal.'},
             'sprite': 'Robi',
             'code': '''forever
  ...
  if <touching (Portal v)?> then // new
    say [I escaped!] for (2) seconds // new
    stop [all v] // new
  end
end'''},
            {'title': {
                'en': 'Add danger: click the Guard sprite and make it walk back and forth.',
                'es': 'Agrega peligro: haz clic en el objeto Guardia y haz que camine de un lado a otro.'},
             'sprite': 'Guard',
             'code': '''when flag clicked // new
go to x: (GUARD_AX) y: (GUARD_AY) // new
forever // new
  glide (2) secs to x: (GUARD_BX) y: (GUARD_BY) // new
  glide (2) secs to x: (GUARD_AX) y: (GUARD_AY) // new
end'''},
            {'title': {
                'en': 'Back on Robi: if the Guard catches Robi, send Robi back to the start.',
                'es': 'Vuelve a Robi: si la Guardia atrapa a Robi, mándalo de vuelta al inicio.'},
             'sprite': 'Robi',
             'code': '''forever
  ...
  if <touching (Guard v)?> then // new
    go to x: (START_X) y: (START_Y) // new
  end
end'''},
            {'title': {
                'en': 'Play! Sneak past the Guard and reach the portal.',
                'es': '¡Juega! Pasa a escondidas junto a la Guardia y llega al portal.'},
             'image': 'flag'},
            {'title': {
                'en': 'Make it yours! Ideas: paint a new maze on the backdrop with the same wall color, add a second Guard, or add a timer.',
                'es': '¡Hazlo tuyo! Ideas: pinta un laberinto nuevo en el fondo con el mismo color de pared, agrega otra Guardia o un cronómetro.'},
             'image': 'thumb'},
        ],
    },
    {
        'id': 'sky-jumper',
        'urlId': 'jumper',
        'name': {'en': 'Lesson 3: Sky Jumper', 'es': 'Lección 3: Saltarín Espacial'},
        'steps': [
            {'title': {
                'en': 'Space rocks are rolling your way! Press the space bar to jump over them. Each rock you jump is a point.',
                'es': '¡Vienen rocas espaciales! Pulsa la barra espaciadora para saltarlas. Cada roca que saltas es un punto.'},
             'image': 'thumb'},
            {'title': {
                'en': 'First make two variables: y speed and score. Click Variables, then Make a Variable for each one.',
                'es': 'Primero crea dos variables: velocidad y y puntos. Haz clic en Variables y luego en Crear una variable para cada una.'},
             'code': '''(y speed)
(score)'''},
            {'title': {
                'en': 'Click the Jumper sprite. Put it on the ground and start its y speed at 0.',
                'es': 'Haz clic en el objeto Saltarín. Ponlo en el suelo y empieza su velocidad y en 0.'},
             'sprite': 'Jumper',
             'code': '''when flag clicked // new
go to x: (-150) y: (-100) // new
set [y speed v] to (0) // new'''},
            {'title': {
                'en': 'Add gravity! In the air the Jumper falls a little faster each moment. On the ground it stops.',
                'es': '¡Agrega gravedad! En el aire el Saltarín cae cada vez más rápido. En el suelo se detiene.'},
             'sprite': 'Jumper',
             'code': '''when flag clicked
go to x: (-150) y: (-100)
set [y speed v] to (0)
forever // new
  change y by (y speed) // new
  if <(y position) > (-100)> then // new
    change [y speed v] by (-1) // new
  else // new
    set [y speed v] to (0) // new
    set y to (-100) // new
  end
end'''},
            {'title': {
                'en': 'Jump! Add this at the bottom of forever. When space is pressed on the ground, the Jumper shoots up.',
                'es': '¡Salta! Agrega esto al final de por siempre. Si pulsas espacio en el suelo, el Saltarín sale disparado.'},
             'sprite': 'Jumper',
             'code': '''forever
  ...
  if <<key (space v) pressed?> and <(y position) = (-100)>> then // new
    set [y speed v] to (18)
  end
end'''},
            {'title': {
                'en': 'Try it! Click the green flag and press space. The Jumper should hop and land.',
                'es': '¡Pruébalo! Haz clic en la bandera verde y pulsa espacio. El Saltarín debe saltar y aterrizar.'},
             'image': 'flag'},
            {'title': {
                'en': 'Click the Rock sprite. Make it roll from the right side to the left side, over and over.',
                'es': 'Haz clic en el objeto Roca. Haz que ruede de la derecha a la izquierda, una y otra vez.'},
             'sprite': 'Rock',
             'code': '''when flag clicked // new
forever // new
  go to x: (250) y: (-110) // new
  repeat until <(x position) < (-240)> // new
    change x by (-8) // new
  end
end'''},
            {'title': {
                'en': 'Still on the Rock: add the new blocks. Crashing ends the game, and every rock you jump over is a point.',
                'es': 'Sigue en la Roca: agrega los bloques nuevos. Si chocas, se acaba el juego, y cada roca que saltas es un punto.'},
             'sprite': 'Rock',
             'code': '''repeat until <(x position) < (-240)>
  change x by (-8)
  if <touching (Jumper v)?> then // new
    switch backdrop to (Game Over v)
    stop [all v]
  end
end
change [score v] by (1) // new'''},
            {'title': {
                'en': 'Click the Stage. Each new game starts on the sky backdrop with 0 points.',
                'es': 'Haz clic en el Escenario. Cada juego nuevo empieza con el fondo del cielo y 0 puntos.'},
             'sprite': 'Stage',
             'code': '''when flag clicked // new
switch backdrop to (Sky v) // new
set [score v] to (0) // new'''},
            {'title': {
                'en': 'Play! Time your jumps. Then make the rocks speed up: on the Rock, change -8 to this.',
                'es': '¡Juega! Calcula bien tus saltos. Luego haz que las rocas aceleren: en la Roca, cambia -8 por esto.'},
             'sprite': 'Rock',
             'code': '''change x by ((-8) - ((score) / (4))) // new'''},
            {'title': {
                'en': 'Make it yours! Ideas: add a jump sound, make a flying rock you have to duck under, or give the Jumper a second costume.',
                'es': '¡Hazlo tuyo! Ideas: agrega un sonido al saltar, una roca voladora que debas esquivar o un segundo disfraz para el Saltarín.'},
             'image': 'thumb'},
        ],
    },
]
