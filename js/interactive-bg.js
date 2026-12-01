/**
 * interactive-bg.js
 * Fondo interactivo y reactivo al movimiento (Canvas Particle Constellation & Waves)
 * E.T.I. Capitán Anselmo Belloso - Edición Zulia & Venezuela
 */
(function() {
    function initCanvas() {
        // Evitar duplicados
        if (document.getElementById('cyber-interactive-canvas')) return;

        var canvas = document.createElement('canvas');
        canvas.id = 'cyber-interactive-canvas';
        canvas.style.position = 'fixed';
        canvas.style.top = '0';
        canvas.style.left = '0';
        canvas.style.width = '100vw';
        canvas.style.height = '100vh';
        canvas.style.pointerEvents = 'none';
        canvas.style.zIndex = '0';
        canvas.style.opacity = '0.75';
        document.body.prepend(canvas);

        var ctx = canvas.getContext('2d');
        var width, height;
        var particles = [];
        var mouse = { x: null, y: null, radius: 140 };

        function resize() {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        }
        window.addEventListener('resize', resize);
        resize();

        window.addEventListener('mousemove', function(e) {
            mouse.x = e.clientX;
            mouse.y = e.clientY;
        });

        window.addEventListener('mouseleave', function() {
            mouse.x = null;
            mouse.y = null;
        });

        var colors = [
            'rgba(37, 99, 235, ',   // Azul venezolano / eléctrico
            'rgba(6, 182, 212, ',   // Cyan Lago de Maracaibo
            'rgba(245, 158, 11, ',  // Dorado Sol de Maracaibo / Rayo Catatumbo
            'rgba(16, 185, 129, '   // Esmeralda Institucional
        ];

        var numParticles = Math.min(Math.floor((window.innerWidth * window.innerHeight) / 14000), 75);

        for (var i = 0; i < numParticles; i++) {
            particles.push({
                x: Math.random() * width,
                y: Math.random() * height,
                vx: (Math.random() - 0.5) * 0.9,
                vy: (Math.random() - 0.5) * 0.9,
                size: Math.random() * 2.5 + 1.2,
                colorBase: colors[Math.floor(Math.random() * colors.length)],
                alpha: Math.random() * 0.4 + 0.3
            });
        }

        var tick = 0;

        function animate() {
            ctx.clearRect(0, 0, width, height);
            tick += 0.01;

            for (var i = 0; i < particles.length; i++) {
                var p = particles[i];

                p.x += p.vx;
                p.y += p.vy;

                // Rebote en bordes
                if (p.x < 0 || p.x > width) p.vx *= -1;
                if (p.y < 0 || p.y > height) p.vy *= -1;

                // Interacción con ratón
                if (mouse.x !== null && mouse.y !== null) {
                    var dx = mouse.x - p.x;
                    var dy = mouse.y - p.y;
                    var dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < mouse.radius) {
                        var force = (mouse.radius - dist) / mouse.radius;
                        var dirX = dx / dist;
                        var dirY = dy / dist;
                        p.x -= dirX * force * 3;
                        p.y -= dirY * force * 3;
                    }
                }

                // Dibujar nodo
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
                ctx.fillStyle = p.colorBase + p.alpha + ')';
                ctx.fill();

                // Conexiones de constelación tecnológica
                for (var j = i + 1; j < particles.length; j++) {
                    var p2 = particles[j];
                    var diffX = p.x - p2.x;
                    var diffY = p.y - p2.y;
                    var d = Math.sqrt(diffX * diffX + diffY * diffY);

                    if (d < 125) {
                        var lineAlpha = (1 - d / 125) * 0.22;
                        ctx.beginPath();
                        ctx.moveTo(p.x, p.y);
                        ctx.lineTo(p2.x, p2.y);
                        ctx.strokeStyle = p.colorBase + lineAlpha + ')';
                        ctx.lineWidth = 0.8;
                        ctx.stroke();
                    }
                }
            }

            requestAnimationFrame(animate);
        }

        animate();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCanvas);
    } else {
        initCanvas();
    }
})();
