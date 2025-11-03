import { deepMerge, isObject, debounce, throttle, generateId, isEmpty, deepClone, uniqueArray } from '../helpers';

describe('helpers', () => {
  describe('deepMerge', () => {
    test('merges objects correctly', () => {
      const target = { a: 1, b: { c: 2 } };
      const source = { b: { d: 3 }, e: 4 };
      const result = deepMerge(target, source);
      
      expect(result).toEqual({ a: 1, b: { c: 2, d: 3 }, e: 4 });
    });
  });

  describe('isObject', () => {
    test('correctly identifies objects', () => {
      expect(isObject({})).toBe(true);
      expect(isObject([])).toBe(false);
      expect(isObject(null)).toBe(false);
      expect(isObject(undefined)).toBe(false);
      expect(isObject('string')).toBe(false);
      expect(isObject(123)).toBe(false);
    });
  });

  describe('debounce', () => {
    jest.useFakeTimers();

    test('debounces function calls', () => {
      const func = jest.fn();
      const debouncedFunc = debounce(func, 1000);

      debouncedFunc();
      debouncedFunc();
      debouncedFunc();

      jest.advanceTimersByTime(1000);

      expect(func).toHaveBeenCalledTimes(1);
    });
  });

  describe('throttle', () => {
    jest.useFakeTimers();

    test('throttles function calls', () => {
      const func = jest.fn();
      const throttledFunc = throttle(func, 1000);

      throttledFunc();
      throttledFunc();
      throttledFunc();

      jest.advanceTimersByTime(1000);

      expect(func).toHaveBeenCalledTimes(1);
    });
  });

  describe('generateId', () => {
    test('generates unique IDs', () => {
      const id1 = generateId();
      const id2 = generateId();
      
      expect(id1).not.toBe(id2);
      expect(typeof id1).toBe('string');
    });
  });

  describe('isEmpty', () => {
    test('correctly identifies empty values', () => {
      expect(isEmpty(null)).toBe(true);
      expect(isEmpty(undefined)).toBe(true);
      expect(isEmpty('')).toBe(true);
      expect(isEmpty('   ')).toBe(true);
      expect(isEmpty([])).toBe(true);
      expect(isEmpty({})).toBe(true);
      
      expect(isEmpty('test')).toBe(false);
      expect(isEmpty([1])).toBe(false);
      expect(isEmpty({ a: 1 })).toBe(false);
    });
  });

  describe('deepClone', () => {
    test('clones objects correctly', () => {
      const obj = { a: 1, b: { c: 2 }, d: [1, 2, 3] };
      const clonedObj = deepClone(obj);
      
      expect(clonedObj).toEqual(obj);
      expect(clonedObj).not.toBe(obj);
      expect(clonedObj.b).not.toBe(obj.b);
      expect(clonedObj.d).not.toBe(obj.d);
    });
  });

  describe('uniqueArray', () => {
    test('removes duplicates from array', () => {
      const arr = [1, 2, 2, 3, 3, 4];
      const uniqueArr = uniqueArray(arr);
      
      expect(uniqueArr).toEqual([1, 2, 3, 4]);
    });
  });
});