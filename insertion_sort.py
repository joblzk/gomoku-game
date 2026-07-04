def insertion_sort(arr):
    """插入排序：将每个元素插入到已排序部分的正确位置"""
    for i in range(1, len(arr)):
        key = arr[i]        # 当前待插入的元素
        j = i - 1

        # 将比 key 大的元素依次后移
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1

        arr[j + 1] = key    # 插入到正确位置

    return arr


# 测试
if __name__ == "__main__":
    data = [64, 34, 25, 12, 22, 11, 90]
    print("排序前:", data)
    insertion_sort(data)
    print("排序后:", data)
