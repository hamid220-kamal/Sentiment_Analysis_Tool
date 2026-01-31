import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

let scene, camera, renderer, core, particles, circle;
let historyStars = null;
let mouseX = 0, mouseY = 0;
let targetColor = new THREE.Color(0x00f3ff); // Default Cyan
let pulseSpeed = 0.01;

export function initScene() {
    // Canvas Container
    const container = document.getElementById('canvas-container');
    if (!container) return; // Guard clause

    // Scene Setup
    scene = new THREE.Scene();
    // scene.fog = new THREE.FogExp2(0x000000, 0.002);

    // Camera
    camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.z = 20;

    // Renderer
    renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    // Controls
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.5;
    controls.enableZoom = false;

    // --- OBJECTS ---

    // 1. The Core (Icosahedron)
    const geometry = new THREE.IcosahedronGeometry(4, 2);
    const material = new THREE.MeshPhongMaterial({
        color: 0x00f3ff,
        emissive: 0x00f3ff,
        emissiveIntensity: 0.2,
        wireframe: true,
        transparent: true,
        opacity: 0.8
    });
    core = new THREE.Mesh(geometry, material);
    scene.add(core);

    // Inner Core
    const innerGeo = new THREE.IcosahedronGeometry(2, 0);
    const innerMat = new THREE.MeshBasicMaterial({
        color: 0xffffff,
        wireframe: false,
        transparent: true,
        opacity: 0.5
    });
    const innerCore = new THREE.Mesh(innerGeo, innerMat);
    core.add(innerCore);

    // 2. Particle Ring
    const particlesGeo = new THREE.BufferGeometry();
    const particlesCount = 2000;
    const posArray = new Float32Array(particlesCount * 3);

    for (let i = 0; i < particlesCount * 3; i++) {
        posArray[i] = (Math.random() - 0.5) * 50;
    }

    particlesGeo.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
    const particlesMat = new THREE.PointsMaterial({
        size: 0.05,
        color: 0x00f3ff,
        transparent: true,
        opacity: 0.5,
        blending: THREE.AdditiveBlending
    });
    particles = new THREE.Points(particlesGeo, particlesMat);
    scene.add(particles);

    // 3. Holographic Circle
    const ringGeo = new THREE.RingGeometry(8, 8.1, 64);
    const ringMat = new THREE.MeshBasicMaterial({
        color: 0x00f3ff,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.3
    });
    circle = new THREE.Mesh(ringGeo, ringMat);
    circle.rotation.x = Math.PI / 2;
    scene.add(circle);

    // --- LIGHTS ---
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    scene.add(ambientLight);

    const pointLight = new THREE.PointLight(0x00f3ff, 2, 50);
    pointLight.position.set(5, 5, 5);
    scene.add(pointLight);

    // Events
    window.addEventListener('resize', onWindowResize);
    document.addEventListener('mousemove', onMouseMove);

    // Start Loop
    animate();
}

function onWindowResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}

function onMouseMove(event) {
    mouseX = (event.clientX / window.innerWidth) * 2 - 1;
    mouseY = -(event.clientY / window.innerHeight) * 2 + 1;
}

function animate() {
    requestAnimationFrame(animate);

    // Core Animation
    if (core && particles && circle) {
        // Rotation
        core.rotation.x += 0.002;
        core.rotation.y += 0.002;
        particles.rotation.y -= 0.001;
        circle.rotation.z += 0.005;

        // Mouse Interaction
        core.rotation.y += mouseX * 0.05;
        core.rotation.x += mouseY * 0.05;

        // Pulsing Core
        const scale = 1 + Math.sin(Date.now() * pulseSpeed * 0.5) * 0.1;
        core.scale.set(scale, scale, scale);

        // Color Interpolation
        core.material.color.lerp(targetColor, 0.05);
        core.material.emissive.lerp(targetColor, 0.05);
        particles.material.color.lerp(targetColor, 0.05);
        circle.material.color.lerp(targetColor, 0.05);
    }

    // Galaxy Rotation
    if (historyStars) {
        historyStars.rotation.y += 0.0005;
    }

    renderer.render(scene, camera);
}

// --- API ---

export function updateGalaxy(historyData) {
    if (historyStars) {
        scene.remove(historyStars);
        historyStars.geometry.dispose();
        historyStars.material.dispose();
    }

    if (!historyData || historyData.length === 0) return;

    const count = historyData.length;
    const geometry = new THREE.BufferGeometry();
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const colorPos = new THREE.Color(0x10b981); // Green
    const colorNeg = new THREE.Color(0xef4444); // Red

    for (let i = 0; i < count; i++) {
        // Random spherical position
        const r = 20 + Math.random() * 30; // Distance from core
        const theta = Math.random() * Math.PI * 2;
        const phi = Math.acos((Math.random() * 2) - 1);

        positions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
        positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
        positions[i * 3 + 2] = r * Math.cos(phi);

        // Color based on sentiment
        const color = historyData[i].sentiment === 'positive' ? colorPos : colorNeg;
        colors[i * 3] = color.r;
        colors[i * 3 + 1] = color.g;
        colors[i * 3 + 2] = color.b;
    }

    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    const material = new THREE.PointsMaterial({
        size: 0.5,
        vertexColors: true,
        transparent: true,
        opacity: 0.8,
        blending: THREE.AdditiveBlending
    });

    historyStars = new THREE.Points(geometry, material);
    scene.add(historyStars);
}

export function pulseCore(volumeFactor) {
    // Modify core scale based on voice volume
    if (core) {
        const baseScale = 1;
        const maxScale = 1.5;
        const targetScale = baseScale + (volumeFactor * (maxScale - baseScale));
        core.scale.setScalar(targetScale);
    }
}

export function updateState(sentiment, confidence, intensity) {
    // sentiment: 'positive' | 'negative'
    // intensity: 0-100

    // Update Color
    if (sentiment === 'positive') {
        targetColor.setHex(0x10b981); // Green
    } else {
        targetColor.setHex(0xef4444); // Red
    }

    // Update Speed based on intensity
    pulseSpeed = 0.01 + (intensity / 100) * 0.05;
}

export function resetState() {
    targetColor.setHex(0x00f3ff); // Cyan
    pulseSpeed = 0.01;
}
