# Android XR and Wear OS: Spatial and Ambient Experiences

> **Extend Android products to head-worn and wrist-worn surfaces by designing for glanceability, comfort, system-managed context, and constrained interaction.**

XR and Wear OS are distinct form factors, but share a product principle: an experience should fit the user's context rather than shrink a phone screen. Android XR includes immersive headsets and glasses experiences; Wear OS includes watch apps, Tiles, complications, and other system surfaces. Start from the user task and the surface, then choose the platform APIs.

For Apple spatial design, see [visionOS & Spatial Computing](./02_VisionOS_and_Spatial.md).

## 1. Choose the Right Android XR Experience

Android XR supports both adapting existing Android applications and building differentiated spatial experiences. Existing 2D app compatibility is an on-ramp, not proof that the app is comfortable or well-designed in XR.

Use the lightest experience that serves the task:

- **Adaptive 2D app:** preserve familiar Android layouts and input; optimize window size, focus, text, and pointer/keyboard behavior.
- **Spatialized UI:** add spatial panels or 3D content where depth materially helps the user.
- **Immersive experience:** take over more of the user's environment only when immersion is central to the task.
- **Glasses experience:** use brief, glanceable or hands-free interactions; respect the device's interaction capabilities and avoid requiring continuous visual attention.

The Jetpack XR SDK builds on Android and Compose concepts for spatialized apps. Other projects may choose Unity, OpenXR, or WebXR; select based on engine needs, target device, team skills, and deployment requirements rather than assuming one framework fits every XR workload.

## 2. Design Spatial UI for Comfort and Control

- Preserve clear hierarchy and readable content at the expected viewing distance.
- Place persistent information in stable, comfortable regions; avoid requiring repeated head movement.
- Keep panels and controls appropriately sized and spaced for the target input method.
- Provide clear focus, selection, and cancellation feedback for gaze, hand, controller, voice, or pointer input as supported.
- Do not infer consent from gaze or treat a glance as a destructive-action confirmation.
- Make motion optional or restrained; let users reduce motion and exit immersive states easily.
- Ask for camera, microphone, or spatial-data access only when needed and explain why.
- Test seated and standing use, different room lighting, accessibility settings, and interruption/re-entry.

Treat spatial tracking and sensor-derived data as sensitive. Request only necessary permissions, process locally when appropriate, and avoid retaining raw spatial or environmental data without a product need and clear disclosure.

## 3. Wear OS Surfaces: App, Tile, and Complication

Choose the surface based on how often the user needs the information:

| Surface | Appropriate use | Design constraint |
|---|---|---|
| Wear app | A focused task with several related steps | Keep navigation and input comfortable on a small screen |
| Tile | Frequently glanced-at status or a quick entry point | Compact, declarative, not a scrollable mini-app |
| Complication | One small, glanceable value/action on a watch face | Fit the complication type and watch-face space |
| Notification | A timely event requiring brief attention or an action | Keep actions relevant and respect notification preferences |

Tiles are described declaratively with ProtoLayout and rendered by the system in a separate environment. They cannot be treated like an ordinary Compose screen and do not scroll. Keep content brief, include a clear action/container, and open the app for richer workflows.

Do not perform frequent network fetches or long-running work inside a Tile service. Use cached data and appropriate background work, handle stale content explicitly, and request refreshes according to system guidance and product value. The system controls scheduling and rendering; a Tile update is not a guaranteed real-time channel.

## 4. Engineering and Validation

For XR, validate runtime compatibility, permissions, focus/input behavior, spatial panel layout, rendering load, and app lifecycle on the target device or supported emulator. For Wear OS, test ambient/low-power behavior, offline and stale states, Tile refresh behavior, complications across shapes, and watch-to-phone connectivity loss.

For both:

- Keep phone, XR, and watch responsibilities clear; don't assume all data is available offline.
- Treat connectivity, synchronization, and background execution as unreliable.
- Provide accessible semantics and alternatives to gesture-only interaction.
- Measure battery, memory, startup, and frame performance on target hardware.
- Document fallback behavior when a capability or sensor is absent.
- Test interrupted sessions, device removal, and permission revocation.

## Interview Scenario

**A fitness app wants to add an XR workout view and a Wear OS Tile. How would you split the work?**

Use the watch Tile for a concise current metric and a route into the watch app; refresh from bounded cached state rather than treating it as a live dashboard. Use XR only if spatial coaching or environmental context improves the workout, keep safety-critical controls visible, and handle tracking loss, interruptions, and user comfort explicitly. Share domain rules and data contracts where useful, but make each surface's interaction and update policy native to its context.

## Further Reading

- [Develop with Android XR](https://developer.android.com/develop/xr)
- [Android XR tools and technologies](https://developer.android.com/develop/xr/tools-technologies)
- [Wear OS Tiles](https://developer.android.com/training/wearables/tiles)
- [Wear OS design principles](https://developer.android.com/design/ui/wear/guides/foundations)

---

[⬅️ Back to Emerging Tech](./README.md) · [📚 Back to the Handbook](../../README.md)
