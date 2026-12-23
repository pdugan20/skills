export const theme = {
  colors: {
    text: '#1c1c1e',
    textMuted: '#6b6b70',
    surface: '#f2f2f7',
    accent: '#3b5bdb',
    accentSubtle: '#e5eaff',
    borderSelected: '#3b5bdb',
  },
  space: { xs: 4, s: 8, m: 12 },
  radius: { pill: 999 },
  typography: {
    body: { fontSize: 16, lineHeight: 22 },
    caption: { fontSize: 12, lineHeight: 16 },
  },
};

export function useTheme() {
  return theme;
}
