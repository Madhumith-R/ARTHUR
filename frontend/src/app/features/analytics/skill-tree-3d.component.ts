import { Component, OnInit, OnDestroy, ElementRef, ViewChild, AfterViewInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

@Component({
  selector: 'app-skill-tree-3d',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="skill-tree-container">
      <h2>Adaptive Learning Path - 3D Skill Tree</h2>
      <div #rendererContainer class="renderer-container"></div>
      <div class="controls-info">
        <p>Click and drag to rotate | Scroll to zoom</p>
      </div>
    </div>
  `,
  styles: [`
    .skill-tree-container {
      width: 100%;
      height: 600px;
      position: relative;
      background: linear-gradient(135deg, #f3f3f0 0%, #e8e8e4 100%);
      border-radius: 8px;
      overflow: hidden;
      border: 1px solid #d7d7d7;
    }

    h2 {
      position: absolute;
      top: 20px;
      left: 20px;
      color: #1c1c1c;
      z-index: 10;
      font-size: 24px;
      text-shadow: none;
    }

    .renderer-container {
      width: 100%;
      height: 100%;
    }

    .controls-info {
      position: absolute;
      bottom: 20px;
      right: 20px;
      background: rgba(240, 240, 236, 0.9);
      color: #1f1f1f;
      padding: 10px 15px;
      border-radius: 4px;
      font-size: 14px;
      border: 1px solid #d0d0cc;
    }
  `]
})
export class SkillTree3DComponent implements OnInit, AfterViewInit, OnDestroy {
  @ViewChild('rendererContainer', { static: false }) rendererContainer!: ElementRef;

  private scene!: THREE.Scene;
  private camera!: THREE.PerspectiveCamera;
  private renderer!: THREE.WebGLRenderer;
  private controls!: OrbitControls;
  private animationId?: number;

  ngOnInit() {}

  ngAfterViewInit() {
    this.initializeThreeJS();
    this.createSkillTree();
    this.animate();
  }

  ngOnDestroy() {
    if (this.animationId) {
      cancelAnimationFrame(this.animationId);
    }
    if (this.renderer) {
      this.renderer.dispose();
    }
  }

  private initializeThreeJS() {
    const container = this.rendererContainer.nativeElement;
    const width = container.clientWidth;
    const height = container.clientHeight;

    // Scene
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xf0f0ec);
    this.scene.fog = new THREE.Fog(0xf0f0ec, 70, 220);

    // Camera
    this.camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    this.camera.position.set(0, 30, 50);

    // Renderer
    this.renderer = new THREE.WebGLRenderer({ antialias: true });
    this.renderer.setSize(width, height);
    this.renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(this.renderer.domElement);

    // Controls
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.05;

    // Lights
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    this.scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 1);
    directionalLight.position.set(10, 10, 10);
    this.scene.add(directionalLight);

    // Handle window resize
    window.addEventListener('resize', () => this.onWindowResize());
  }

  private createSkillTree() {
    // Create skill nodes in a tree structure
    const levels = [
      { y: 0, skills: ['Fundamentals'], color: 0x1d1d1d, mastery: 1.0 },
      { y: 10, skills: ['Basics 1', 'Basics 2'], color: 0x383838, mastery: 0.8 },
      { y: 20, skills: ['Intermediate 1', 'Intermediate 2', 'Intermediate 3'], color: 0x565656, mastery: 0.6 },
      { y: 30, skills: ['Advanced 1', 'Advanced 2'], color: 0x747474, mastery: 0.3 },
      { y: 40, skills: ['Expert'], color: 0x8d8d8d, mastery: 0.0 }
    ];

    levels.forEach((level, levelIndex) => {
      const skillCount = level.skills.length;
      const spacing = 15;

      level.skills.forEach((skillName, index) => {
        const x = (index - (skillCount - 1) / 2) * spacing;
        const y = level.y;
        const z = 0;

        // Create skill node
        const geometry = new THREE.SphereGeometry(2, 32, 32);
        const material = new THREE.MeshPhongMaterial({
          color: level.color,
          emissive: level.color,
          emissiveIntensity: level.mastery * 0.5,
          shininess: 100
        });
        const sphere = new THREE.Mesh(geometry, material);
        sphere.position.set(x, y, z);
        this.scene.add(sphere);

        // Add glow effect for mastered skills
        if (level.mastery > 0.7) {
          const glowGeometry = new THREE.SphereGeometry(2.5, 32, 32);
          const glowMaterial = new THREE.MeshBasicMaterial({
            color: level.color,
            transparent: true,
            opacity: 0.3
          });
          const glow = new THREE.Mesh(glowGeometry, glowMaterial);
          glow.position.copy(sphere.position);
          this.scene.add(glow);
        }

        // Connect to previous level
        if (levelIndex > 0) {
          const prevLevel = levels[levelIndex - 1];
          prevLevel.skills.forEach((_, prevIndex) => {
            const prevX = (prevIndex - (prevLevel.skills.length - 1) / 2) * spacing;
            const prevY = prevLevel.y;

            const points = [
              new THREE.Vector3(prevX, prevY, 0),
              new THREE.Vector3(x, y, 0)
            ];
            const lineGeometry = new THREE.BufferGeometry().setFromPoints(points);
            const lineMaterial = new THREE.LineBasicMaterial({
              color: 0x8a8a8a,
              opacity: 0.6,
              transparent: true
            });
            const line = new THREE.Line(lineGeometry, lineMaterial);
            this.scene.add(line);
          });
        }

        // Add text label
        const canvas = document.createElement('canvas');
        const context = canvas.getContext('2d')!;
        canvas.width = 256;
        canvas.height = 64;
        context.fillStyle = '#202020';
        context.font = 'bold 24px Arial';
        context.textAlign = 'center';
        context.fillText(skillName, 128, 40);

        const texture = new THREE.CanvasTexture(canvas);
        const spriteMaterial = new THREE.SpriteMaterial({ map: texture });
        const sprite = new THREE.Sprite(spriteMaterial);
        sprite.position.set(x, y + 3, z);
        sprite.scale.set(8, 2, 1);
        this.scene.add(sprite);
      });
    });

    // Add grid helper
    const gridHelper = new THREE.GridHelper(100, 20, 0xb8b8b8, 0xd7d7d7);
    this.scene.add(gridHelper);
  }

  private animate() {
    this.animationId = requestAnimationFrame(() => this.animate());
    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }

  private onWindowResize() {
    const container = this.rendererContainer.nativeElement;
    const width = container.clientWidth;
    const height = container.clientHeight;

    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height);
  }
}
