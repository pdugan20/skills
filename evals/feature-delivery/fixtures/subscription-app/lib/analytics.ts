export type AnalyticsEvent = "subscription_started" | "subscription_canceled" | "plan_changed";

export function track(event: AnalyticsEvent, properties: Record<string, string>) {
  void event;
  void properties;
}
