## **9. Converting Callbacks to Flows (`callbackFlow` & `awaitClose`)**

### **Problem**: Bridge legacy callback-based Android/SDK APIs into cold, cancellable Kotlin Flows

### **Location Listener Example**
- This example uses the framework `LocationListener` on Android 11 (API 30) or later. For earlier releases implement the remaining callbacks or use AndroidX `LocationListenerCompat`. Check location permission and provider availability before registration. A main looper selects the callback thread.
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

    check(registerListener(listener, sensor, SensorManager.SENSOR_DELAY_UI)) {
        "Accelerometer registration failed"
    }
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
            val document = try {
                snapshot?.takeIf { it.exists() }?.toObject(Document::class.java)
            } catch (error: RuntimeException) {
                close(error)
                return@addSnapshotListener
            }
            trySend(document)
        }

    awaitClose { listener.remove() }
}
```

> These excerpts allow dropped samples. `trySend` can fail on a full or closed channel. Use `conflate()` for latest-state displays or design explicit buffering and recovery when every event matters.
