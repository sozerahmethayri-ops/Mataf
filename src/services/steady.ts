// Web ve iOS: ekran kapanınca konum kesilir ve sayaç durur; ekran açık tutulur (useAwake). Android'de sayım ekran
// kapalıyken de sürer (steady.android.ts).
import type { LocationObject } from 'expo-location';

import type { SteadyNote } from './steady.types';

export * from './steady.types';

/** Sayım ekran kapalıyken de sürebiliyor mu */
export const CAN_STEADY: boolean = false;
export const startSteady = async (_me: object, _note: SteadyNote): Promise<boolean> => false;
export const noteSteady = (_me: object, _note: SteadyNote): void => undefined;
export const stopSteady = (_me: object): void => undefined;
export const steadyTick = (_here: boolean): void => undefined;
export const clearSteady = (): void => undefined;
export function watchSteady(_got: (l: LocationObject) => void): { remove: () => void } {
  throw new Error('watchSteady yalnız Android’de');
}
