import { initializeApp } from 'https://www.gstatic.com/firebasejs/13.4.0/firebase-app.js';
import {
  getAuth, initializeAuth, inMemoryPersistence, onAuthStateChanged, signOut,
  signInWithEmailAndPassword, createUserWithEmailAndPassword, updateProfile,
  updatePassword, reauthenticateWithCredential, EmailAuthProvider,
} from 'https://www.gstatic.com/firebasejs/13.4.0/firebase-auth.js';
import {
  getDatabase, ref, get, set, update, remove, serverTimestamp,
} from 'https://www.gstatic.com/firebasejs/13.4.0/firebase-database.js';
import { firebaseConfig, bootstrapTeachers } from './firebase-config.js';

// Логин Firebase-те email ретінде сақталады: aigerim → aigerim@md-course.local
const DOMAIN = 'md-course.local';
export const toEmail = (login) => (login.includes('@') ? login : `${login}@${DOMAIN}`).trim().toLowerCase();
export const loginOf = (email) => (email || '').replace('@' + DOMAIN, '');

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getDatabase(app);
const memberRef = (uid) => ref(db, 'members/' + uid);

async function memberOf(user) {
  const snap = await get(memberRef(user.uid));
  if (snap.exists()) return snap.val();
  if (bootstrapTeachers.includes(user.uid)) {
    const data = { name: user.displayName || 'Мұғалім', login: loginOf(user.email), role: 'teacher', createdAt: serverTimestamp() };
    await set(memberRef(user.uid), data);
    return data;
  }
  return null;
}

// cb({ user, member }) — рұқсаты бар; cb(null, reason) — жоқ ('signed-out' | 'denied' | 'error').
export function watch(cb) {
  onAuthStateChanged(auth, async (user) => {
    if (!user) return cb(null, 'signed-out');
    try {
      const member = await memberOf(user);
      if (member) return cb({ user, member });
      await signOut(auth);
      cb(null, 'denied');
    } catch (e) {
      console.error(e);
      cb(null, 'error');
    }
  });
}

export const logout = () => signOut(auth);
export const login = (name, pass) => signInWithEmailAndPassword(auth, toEmail(name), pass);

export async function changePassword(oldPass, newPass) {
  const user = auth.currentUser;
  await reauthenticateWithCredential(user, EmailAuthProvider.credential(user.email, oldPass));
  await updatePassword(user, newPass);
}

// Мұғалім жаңа қатысушы ашады. Бөлек Firebase данасы мұғалімнің сессиясын өшірмейді.
// grade: '7' | '8' | '7-8'. Оқушының құпия сөзі members/{uid} ішінде сақталады: оны тек мұғалімдер мен
// оқушының өзі оқи алады. Мұғалімнің құпия сөзі дерекқорға жазылмайды.
export async function createMember({ name, login: loginName, password, role, grade }) {
  const helper = initializeApp(firebaseConfig, 'creator-' + Date.now());
  const helperAuth = initializeAuth(helper, { persistence: inMemoryPersistence });
  const cred = await createUserWithEmailAndPassword(helperAuth, toEmail(loginName), password);
  await updateProfile(cred.user, { displayName: name });
  await signOut(helperAuth);
  await set(memberRef(cred.user.uid), {
    name, login: loginOf(cred.user.email), role, grade, createdAt: serverTimestamp(),
    ...(role === 'student' ? { password } : {}),
  });
  return cred.user.uid;
}

export async function listMembers() {
  const snap = await get(ref(db, 'members'));
  return Object.entries(snap.val() || {}).map(([uid, m]) => ({ uid, ...m }));
}
export const setGrade = (uid, grade) => update(memberRef(uid), { grade });
export const removeMember = (uid) => remove(memberRef(uid));
export const currentUid = () => auth.currentUser && auth.currentUser.uid;

const MESSAGES = {
  'auth/invalid-credential': 'Логин немесе құпия сөз қате.',
  'auth/wrong-password': 'Құпия сөз қате.',
  'auth/user-not-found': 'Мұндай логин жоқ.',
  'auth/email-already-in-use': 'Бұл логин бос емес. Басқа логин таңдаңыз.',
  'auth/invalid-email': 'Логин дұрыс емес: тек латын әріптері, сандар, нүкте, сызықша.',
  'auth/weak-password': 'Құпия сөз кемінде 6 таңбадан тұруы керек.',
  'auth/missing-password': 'Құпия сөзді енгізіңіз.',
  'auth/too-many-requests': 'Әрекет тым көп. Біраз күтіп, қайта көріңіз.',
  'auth/network-request-failed': 'Интернет байланысы жоқ. Қайта көріңіз.',
  'PERMISSION_DENIED': 'Бұл әрекетке рұқсат жоқ.',
};
export const errorText = (e) => MESSAGES[e && e.code] || (/permission_denied/i.test(e && e.message) && MESSAGES.PERMISSION_DENIED) || 'Қате орын алды. Қайта көріңіз.';
