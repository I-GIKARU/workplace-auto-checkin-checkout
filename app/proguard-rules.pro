# Add project specific ProGuard rules here.
-keep class com.awmp.attendance.data.** { *; }
-keepclassmembers class * {
    @com.google.gson.annotations.SerializedName <fields>;
}
