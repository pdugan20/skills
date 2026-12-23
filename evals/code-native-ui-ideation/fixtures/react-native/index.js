import { registerRootComponent } from 'expo';
import App from './src/App';

const Root = process.env.EXPO_PUBLIC_STORYBOOK_ENABLED === 'true' ? require('./.rnstorybook').default : App;
registerRootComponent(Root);
