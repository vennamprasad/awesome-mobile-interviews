# 🎨 Android User Experience (UX) & Material Design

> **Guidelines and interview preparation for modern Android UX: Material Design 3 (Material You), Dynamic Color, Accessibility (a11y), Motion & Haptics, and Responsive Form Factors.**

![MaterialDesign](https://img.shields.io/badge/Design-Material_Design_3-7F52FF?style=for-the-badge&logo=materialdesign)
![Accessibility](https://img.shields.io/badge/UX-Accessibility_&_A11y-blue?style=for-the-badge)
![Adaptability](https://img.shields.io/badge/Screens-Foldables_&_Tablets-green?style=for-the-badge)

---

## 📖 Chapter Index

- **[Android UX Interview Guide](./01_ux_and_material_design.md)**
  - **1. Material Design Evolution:** Material 2 (M2) vs Material Design 3 (M3 / Material You), tonal color palettes, dynamic theming extracted from user wallpaper (`dynamicDarkColorScheme`, `dynamicLightColorScheme`), and typography tokens.
  - **2. Mobile Accessibility (a11y):** Minimum touch target sizes (48dp x 48dp), content descriptions for screen readers (TalkBack), traversal order, color contrast ratios (WCAG AA 4.5:1), and high-contrast text support.
  - **3. Navigation UX Patterns:** Bottom navigation bars, Navigation Rails (tablets/foldables), Navigation Drawers, predictive back gestures (opt-in Android 13–15, default targeting Android 16+), and back-stack ergonomics.
  - **4. Dark Mode & System Theming:** `Theme.Material3.DayNight`, contrast adaptation, avoiding pure black (`#000000`) in dark mode surfaces to preserve elevation shadowing.
  - **5. Micro-interactions & Haptic Feedback:** `HapticFeedbackConstants` (`View.performHapticFeedback`) / `VibratorManager` (API 31+), animated state icons, pull-to-refresh ergonomics, and skeleton shimmer loaders.
  - **6. Large Screens & Foldables:** Window Size Classes (`Compact`, `Medium`, `Expanded`), list-detail layouts, hinge angles, and posture-aware UI.
