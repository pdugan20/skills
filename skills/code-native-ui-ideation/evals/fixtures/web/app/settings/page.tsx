import { settingsSections } from '../../data/settings';

/** Account settings. Every section renders as a flat list today. */
export default function SettingsPage() {
  return (
    <main>
      <h1>Settings</h1>
      {settingsSections.map((section) => (
        <section key={section.id}>
          <h2>{section.title}</h2>
          {section.fields.map((field) => (
            <label key={field.id}>
              {field.label}
              <input name={field.id} defaultValue={field.value} />
            </label>
          ))}
        </section>
      ))}
    </main>
  );
}
