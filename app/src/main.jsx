import {createRoot} from 'react-dom/client';import {MotionConfig} from 'motion/react';import './index.css';import App from './App.jsx';
// reducedMotion="user": když má systém zapnuté „omezit pohyb“, animace se vypnou
createRoot(document.getElementById('root')).render(<MotionConfig reducedMotion="user"><App/></MotionConfig>);
