## **9. Converting Callbacks to Flows (`callbackFlow` & `awaitClose`)**

### **Problem**: Bridge legacy callback-based Android/SDK APIs into cold, cancellable Kotlin Flows

### **Location Listener Example**
- Use `Looper.getMainLooper()` (or a dedicated handler `Looper`) so `requestLocationUpdates` works safely regardless of which dispatcher calls `.collect()`.
- Always pair `callbackFlow` with **`awaitClose { ... }`** to unregister listeners when the collector cancels or fails.

```kotlin
class LocationRepository(private val locationManager: LocationManager) {

    @SuppressLint("MissingPermission")
    fun observeLocation(): Flow<Location> = callbackFlow {
        val callback = object : LocationListener {
            override fun onLocationChanged(location: Location) {
                trySend(location)
            }

            override fun onProviderDisabled(provider: String) {
                close(IllegalStateException("Location provider disabled: $provider"))
            }
        }

        locationManager.requestLocationUpdates(
            LocationManager.GPS_PROVIDER,
            1_000L,
            10f,
            callback,
            Looper.getMainLooper()
        )

        awaitClose {
            locationManager.removeUpdates(callback)
        }
    }
}
```

### **Sensor & Firebase Firestore Examples**

```kotlin
fun SensorManager.observeAccelerometer(sensor: Sensor): Flow<FloatArray> = callbackFlow {
    val listener = object : SensorEventListener {
        override fun onSensorChanged(event: SensorEvent) {
            trySend(event.values.copyOf())
        }

        override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit
    }

    registerListener(listener, sensor, SensorManager.SENSOR_DELAY_UI)
    awaitClose { unregisterListener(listener) }
}

fun observeDocument(firestore: FirebaseFirestore, docId: String): Flow<Document?> = callbackFlow {
    val listener = firestore.collection("docs")
        .document(docId)
        .addSnapshotListener { snapshot, error ->
            if (error != null) {
                close(error)
                return@addSnapshotListener
            }
            // Safe conversion: snapshot may exist=false or fields may fail deserialization
            trySend(snapshot?.takeIf { it.exists() }?.toObject(Document::class.java))
        }

    awaitClose { listener.remove() }
}
```

> **Tip:** Prefer `trySendBlocking` only when backpressure matters on a non-main thread; in UI/SDK callbacks, `trySend` is non-blocking (paired with `.buffer()` or `.conflate()` if emissions arrive rapidly).
