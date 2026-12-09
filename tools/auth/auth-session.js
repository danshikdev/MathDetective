import { initializeApp } from 'https://www.gstatic.com/firebasejs/13.4.0/firebase-app.js';
import {
  getAuth, onAuthStateChanged, signOut, signInWithEmailAndPassword,
  createUserWithEmailAndPassword, updateProfile, sendPasswordResetEmail,
} from 'https://www.gstatic.com/firebasejs/13.4.0/firebase-auth.js';
import { firebaseConfig } from './firebase-config.js';

export const configured = !!firebaseConfig;
const auth = configured ? getAuth(initializeApp(firebaseConfig)) : null;
if (auth) auth.languageCode = 'kk';

// Баптаулар әлі жоқ болса, курс ашық күйінде қалады ('open').
export function watch(cb) {
  if (!auth) { cb('open'); return; }
  onAuthStateChanged(auth, cb);
}
export const logout = () => signOut(auth);
export const login = (email, pass) => signInWithEmailAndPassword(auth, email, pass);
export async function register(name, email, pass) {
  const cred = await createUserWithEmailAndPassword(auth, email, pass);
  await updateProfile(cred.user, { displayName: name });
  return cred.user;
}
export const resetPassword = (email) => sendPasswordResetEmail(auth, email);

const MESSAGES = {
  'auth/invalid-credential': 'Email немесе құпия сөз қате.',
  'auth/wrong-password': 'Email немесе құпия сөз қате.',
  'auth/user-not-found': 'Мұндай email-мен тіркелген қолданушы жоқ.',
  'auth/email-already-in-use': 'Бұл email бұрын тіркелген. «Кіру» бетінен кіріңіз.',
  'auth/invalid-email': 'Email дұрыс жазылмаған.',
  'auth/weak-password': 'Құпия сөз кемінде 6 таңбадан тұруы керек.',
  'auth/missing-password': 'Құпия сөзді енгізіңіз.',
  'auth/too-many-requests': 'Әрекет тым көп. Біраз күтіп, қайта көріңіз.',
  'auth/network-request-failed': 'Интернет байланысы жоқ. Қайта көріңіз.',
  'auth/operation-not-allowed': 'Firebase-те Email/Password арқылы кіру қосылмаған.',
};
export const errorText = (e) => MESSAGES[e && e.code] || 'Қате орын алды. Қайта көріңіз.';
