# Questions

Questions for the user, one entry each; `python3 .claude/gw/scripts/questions.py` reads and rewrites this
file (format: header of scripts/questions.py). Answer by number: `questions.py answer "5. a, 6. ok"`.

## Q-1
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Qué nombres llevan los perfiles? (DDD §4)
- Recommendation: Recién llegado, Lector, Conocedor, Explorador, Travieso, Inspector y Veterano; en código, newcomer, reader, insider, explorer, breaker, inspector y regular.
- Answer: ok
- Answered: 2026-12-29

## Q-2
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: Un subagente normal hereda las instrucciones del repo, así que sabe de más. ¿Se lanza al que no debe saber nada como un proceso aparte (claude -p) desde una carpeta vacía? (DDD §5)
- Recommendation: Sí: gasta de la misma suscripción, y en una prueba propia solo le quedó a la vista la carpeta y el correo de la cuenta. Los que conocen el producto siguen siendo subagentes.
- Answer: ok
- Answered: 2026-12-29

## Q-3
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Qué repos entran en el catálogo? En la carpeta hay también dos de otra cuenta, un fork y alguno sin nada que usar todavía. (DDD §7)
- Recommendation: Solo los de la cuenta Zeldris que ya tengan algo que usar; los demás entran cuando lo tengan. Los de la otra cuenta, fuera salvo que lo pidas.
- Answer: ok
- Answered: 2026-12-29

## Q-4
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Se prueban también los productos privados, si este repo es público? (DDD §8 y §9)
- Recommendation: Sí, pero su ficha, sus rastros y sus informes se quedan en la máquina, y los hallazgos van por gvsd. Aquí no aparece ni su nombre.
- Answer: ok
- Answered: 2026-12-29

## Q-5
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Con qué producto se hace la primera ronda? (DDD §10)
- Recommendation: Portal-Galivelop: web pública, sin cuentas y en tres idiomas; al recién llegado le basta una dirección. Se prueba una copia local. Después, el generador de imágenes con su motor falso.
- Answer: ok
- Answered: 2026-12-29

## Q-6
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Los hallazgos se envían solos a su repo o los apruebas tú antes? (DDD §5)
- Recommendation: Los apruebas en lista, por número, hasta la 0.5; con la tasa de aceptados medida, se decide si los confirmados salen solos.
- Answer: ok
- Answered: 2026-12-29

## Q-7
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Qué gasto se permite por ronda? (DDD §8)
- Recommendation: Como mucho 10 sesiones por ronda y 30 minutos por sesión; Sonnet para probar y Opus para arbitrar. Se ajusta con el coste medido en la primera ronda.
- Answer: ok
- Answered: 2026-12-29

## Q-8
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Cuándo se lanza una ronda? (DDD §10)
- Recommendation: A mano al principio; desde la 0.7, además, cuando un repo la pida por gvsd antes de publicar una versión. Nada programado por ahora.
- Answer: ok
- Answered: 2026-12-29

## Q-9
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿El sistema es una orden gvbt en Python más unas skills, o solo skills? (DDD §5)
- Recommendation: Orden más skills: el aislamiento, los topes y los rastros tienen que cumplirse siempre, y eso lo garantiza un programa, no unas instrucciones.
- Answer: ok
- Answered: 2026-12-29

## Q-10
- Refs: BT-1
- Status: answered
- Asked: 2026-12-29
- Question: ¿Qué licencia lleva el repo? Ahora no tiene ninguna.
- Recommendation: La de los repos hermanos: MIT para el código y CC BY-NC-SA 4.0 para el contenido.
- Answer: ok
- Answered: 2026-12-29

## Q-11
- Refs: BT-4
- Status: answered
- Asked: 2026-12-29
- Question: ¿Los perfiles que no conocen el producto ven solo lo visible en pantalla? Con Playwright MCP tal cual ven la página entera de golpe: las tres sesiones pulsaron un enlace del pie sin bajar. (DDD §4, §5 y §9)
- Recommendation: Sí: solo lo que cabe en la ventana y sin el destino de los enlaces, y baja con la rueda como una persona. En la portada pasa de 35.000 a 3.400 caracteres. Conocedor, Explorador e Inspector siguen pudiendo leer la página entera.
- Answer: ok
- Answered: 2026-12-29

## Q-12
- Refs: BT-4
- Status: answered
- Asked: 2026-12-29
- Question: ¿Las tres repeticiones de una misión llevan rasgos distintos? Con los mismos, las tres sesiones hicieron las mismas seis llamadas. (DDD §4 y §6, D-18)
- Recommendation: Sí: misma misión, y cada repetición con su experiencia, paciencia y tamaño de pantalla. «2 de 3» pasa a decir en cuántas personas distintas salió; el árbitro sigue repitiendo los pasos exactos.
- Answer: ok
- Answered: 2026-12-29
