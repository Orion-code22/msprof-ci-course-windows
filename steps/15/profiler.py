# 后面的测试与打包继续使用同一个函数。
def total(durations):
    if any(value < 0 for value in durations):
        raise ValueError('耗时不能小于 0')
    return sum(durations)


if __name__ == '__main__':
    print('total_us =', total([12, 8]))
